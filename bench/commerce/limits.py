"""Transport limits only. Synthetic responses never count towards operation coverage."""
import json
import secrets

import bench


def execute(kind, config, inputs):
    """Keep the run ID for paged reads of large results."""
    flow = bench.call("FlowService/CreateFlow", name="Commerce limits")["flow"]
    start = flow["nodes"][0]
    flow.update(nodes=[start, dict(id="step", type=kind, configJson=json.dumps(config))],
                edges=[{"from": start["id"], "to": "step"}])
    run = bench.call("RunService/StartRun", flowId=flow["id"], draft=flow, inputJson=json.dumps(inputs))["runId"]
    bench.call("RunService/WatchRun", runId=run)
    return run, bench.call("RunService/GetRun", runId=run)["state"]["run"]


def aggregate(kind, account, paths, count, large=False):
    """Fetch large outputs in pages; bench.run returns only the first 500 rows."""
    config = dict(credential=account, resource="rest", operation="rest.request", path="V1/{file}")
    run, state = execute(kind, config, [{"file": name} for name in paths])
    if state["status"] == "failed":
        return state["error"]
    assert state["status"] == "succeeded"
    step = 1 if large else 500
    for offset in range(0, count, step):
        page = bench.call("RunService/GetNodeData", runId=run, nodeId="step", side="DATA_SIDE_OUTPUT",
                          offset=offset, limit=step)
        assert int(page["total"]) == count
        rows = json.loads(page["itemsJson"])
        if large:
            assert rows == [{"data": "x" * (int(paths[offset].split(".")[0]) - 11)}]
        else:
            assert rows == [{"value": i % 10000} for i in range(offset, min(offset + step, count))]
    return "succeeded"


def verify(plugin, kind):
    limit = 2 * 1024 * 1024
    shop = bench.credential(plugin, "access token", "Attribute paging", origin="https://commerce.bench.test",
                            token=(bench.STATE / "co-token").read_text().strip())
    paging = dict(credential=shop, resource="attribute", operation="productAttribute.list",
                  returnAll=True, pageSize=1, fields="items[attribute_code],total_count")
    status, actual, error = bench.run(kind, dict(paging, limit=16))
    assert status == "succeeded" and len(actual) == len({row["attribute_code"] for row in actual}) == 16
    status, rows, error = bench.run(kind, dict(paging, limit=17))
    assert status == "failed" and not rows and "HTTP request limit reached" in error
    assert bench.run(kind, dict(paging, pageSize=16, limit=16))[:2] == ("succeeded", actual)
    # Use a private, disposable directory on the bench Apache server. No shop
    # account is needed. The endpoint returns only the received body length.
    prefix = "size-" + secrets.token_hex(8)
    directory = "/var/www/html/pub/" + prefix
    container = bench.compose("ps", "-q", "commerce")
    if not container:
        raise RuntimeError("Start the disposable commerce service first")

    def php(code):
        bench.sh("docker", "exec", "-i", container, "php", "--", directory, stdin="<?php\n" + code)

    php(r"""
        $root = $argv[1] . '/rest/V1';
        mkdir($root . '/import', 0755, true);
        foreach ([-2, -1, 0, 1] as $delta) {
            $size = 2097152 + $delta;
            file_put_contents("$root/$size.json", json_encode(['data' => str_repeat('x', $size-11)]));
        }
        file_put_contents("$root/rows.json", json_encode(range(0, 9999)));
        file_put_contents("$root/extra.json", "[0]");
        file_put_contents("$root/.htaccess", "<Files products>\nSetHandler application/x-httpd-php\n</Files>\n");
        file_put_contents("$root/products", <<<'PHP'
        <?php
        $criteria = $_GET['searchCriteria'];
        $page = (int) $criteria['currentPage'];
        $size = (int) file_get_contents(__DIR__ . '/size');
        $result = ['items' => [['sku' => 'page-' . $page, 'name' => '']], 'total_count' => 2];
        $result['items'][0]['name'] = str_repeat('x', $size - strlen(json_encode($result)));
        echo json_encode($result);
        PHP);
        file_put_contents("$root/import/.htaccess", "SetHandler application/x-httpd-php\n");
        touch("$root/import/calls");
        chown("$root/import/calls", 'www-data');
        foreach (['json', 'csv'] as $name) {
            file_put_contents("$root/import/$name", '<?php file_put_contents(__DIR__."/calls", "1", FILE_APPEND); echo json_encode(["bytes" => strlen(file_get_contents("php://input"))]);');
        }
    """)
    results = {"16 single-row pages": "matched one 16-row page", "17 pages": error}
    try:
        account = bench.credential(plugin, "access token", "Body limits " + prefix,
                                   origin="https://commerce.bench.test/" + prefix, token=secrets.token_hex(16))
        for size in (limit - 1, limit, limit + 1):
            status, rows, error = bench.run(kind, dict(credential=account, resource="rest",
                                                     operation="rest.request", path=f"V1/{size}.json"))
            if size <= limit:
                assert status == "succeeded" and rows == [{"data": "x" * (size - 11)}], (status, error)
            else:
                assert status == "failed" and "exceeds 2 MiB" in error and not rows, (status, error)
            results[f"response {size}"] = status
            php(f"file_put_contents($argv[1] . '/rest/V1/size', '{size}');")
            search = dict(credential=account, resource="product", operation="product.list",
                          returnAll=True, pageSize=1, limit=2)
            # Fetch the two large rows separately to stay within the gRPC message limit.
            run, state = execute(kind, search, [{}])
            if size > limit:
                assert state["status"] == "failed" and "exceeds 2 MiB" in state["error"]
            else:
                assert state["status"] == "succeeded", state.get("error")
                for offset in (0, 1):
                    page = bench.call("RunService/GetNodeData", runId=run, nodeId="step", side="DATA_SIDE_OUTPUT",
                                      offset=offset, limit=1)
                    row, = json.loads(page["itemsJson"])
                    assert int(page["total"]) == 2 and row["sku"] == f"page-{offset + 1}"
                    envelope = json.dumps({"items": [row], "total_count": 2}, separators=(",", ":"))
                    assert len(envelope) == size and row["name"].strip("x") == ""
            results[f"product page {size}"] = state["status"]

        for mode in ("json", "csv"):
            config = dict(credential=account, resource="import", operation=f"import.{mode}")
            if mode == "csv":
                config["csvData"] = "{data}"

            def send(n):
                # The UI proxy rejects multi-MiB StartRun requests. Produce the
                # input on the worker, just as a real import flow would.
                php(f"""file_put_contents($argv[1] . '/rest/V1/input.json',
                    json_encode(['data' => str_repeat('x', {n})]));""")
                flow = bench.call("FlowService/CreateFlow", name="Import limits")["flow"]
                start = flow["nodes"][0]
                load = dict(credential=account, resource="rest", operation="rest.request", path="V1/input.json")
                flow.update(nodes=[start, dict(id="load", type=kind, configJson=json.dumps(load)),
                                   dict(id="step", type=kind, configJson=json.dumps(config))],
                            edges=[{"from": start["id"], "to": "load"}, {"from": "load", "to": "step"}])
                return bench.execute(flow)

            status, rows, error = send(3)
            assert status == "succeeded" and "bytes" in rows[0], (status, error)
            available = limit - rows[0]["bytes"]
            n = 3 + (available // 4 * 3 if mode == "csv" else available)
            size = limit - (available % 4 if mode == "csv" else 0)
            status, rows, error = send(n)
            assert status == "succeeded" and rows[0]["bytes"] == size, (mode, size, status, error)
            results[f"{mode} {size}"] = status
            calls = bench.sh("docker", "exec", container, "cat", directory + "/rest/V1/import/calls")
            status, rows, error = send(n + 1)
            over = size + (4 if mode == "csv" else 1)
            assert status == "failed" and f"{over} bytes" in error and not rows, (mode, over, status, error)
            assert bench.sh("docker", "exec", container, "cat", directory + "/rest/V1/import/calls") == calls
            results[f"{mode} {over}"] = status
            assert send(3)[0] == "succeeded"
        for count, delta in [(4, 0), (6, 0), (7, 0), (8, 0), (8, 1)]:
            paths = [f"{limit - 2 + delta}.json"] + [f"{limit - 1}.json"] * (count - 1)
            result = aggregate(kind, account, paths, count, large=True)
            results[f"REST {count * limit + delta} bytes"] = result.splitlines()[-1]
            print(count * limit + delta, result.splitlines()[-1], flush=True)
            if delta:
                assert "Custom REST output exceeds 16 MiB" in result
            elif result != "succeeded":
                assert count > 4 and "all fuel consumed" in result
        for count in (1, 10):
            result = aggregate(kind, account, ["rows.json"] * count, count * 10000)
            results[f"REST {count * 10000} rows"] = result
            assert result == "succeeded", result
        results["REST 100001 rows"] = aggregate(kind, account, ["rows.json"] * 10 + ["extra.json"], 100001)
        assert "Custom REST output exceeds 100,000 items" in results["REST 100001 rows"]
        assert bench.run(kind, dict(credential=account, resource="rest", operation="rest.request",
                                   path="V1/extra.json"))[:2] == ("succeeded", [{"value": 0}])
        return results
    finally:
        bench.sh("docker", "exec", container, "rm", "-rf", directory)


if __name__ == "__main__":
    import sys
    if not __debug__:
        raise SystemExit("Run without -O so the checks are active.")
    candidate, = [p for p in bench.call("PluginService/ListPlugins")["plugins"]
                  if p["package"] == "adobe-commerce" and p["version"] == sys.argv[1]]
    print(json.dumps(verify(candidate, bench.node(candidate, "adobecommerce.api")), indent=2))
