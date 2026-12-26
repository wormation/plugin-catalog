"""Verify the split Commerce picker contract on a disposable shop after check.py."""
import json
import secrets
import sys

import bench
from check import shop


def outlet():
    """Localize a single SKU in a second view of the same disposable website."""
    bench.compose("exec", "-T", "-u", "www-data", "commerce", "php", "-r", r'''
        require "app/bootstrap.php";
        $objects = Magento\Framework\App\Bootstrap::create(BP, $_SERVER)->getObjectManager();
        $objects->get(Magento\Framework\App\State::class)->setAreaCode("adminhtml");
        $store = $objects->create(Magento\Store\Model\Store::class)->load("outlet", "code");
        $store->setCode("outlet")->setWebsiteId(1)->setGroupId(1)
              ->setName("Outlet")->setIsActive(1)->save();
        $product = $objects->get(Magento\Catalog\Api\ProductRepositoryInterface::class)
                           ->get("PICK-26", false, $store->getId());
        $product->setName("Outlet product 26");
        $product->getResource()->saveAttribute($product, "name");
    ''')
    bench.compose("exec", "-T", "-u", "www-data", "commerce", "php", "bin/magento", "cache:clean", "config")


def verify(plugin):
    shop_type, = [c["id"] for c in plugin["credentialRequests"] if "access token" in c["label"]]
    account = bench.credential(plugin, "access token", "Commerce demo", origin="https://commerce.bench.test",
                               store_code="default", token=(bench.STATE / "co-token").read_text().strip())
    flow = bench.call("FlowService/CreateFlow", name="Commerce product picker")["flow"]
    routes = json.loads(plugin["lookupsJson"])
    declared = {(k, "choices:" + key) for k, kind in routes.items() for key in kind["routes"]}
    assert declared == {(x["kind"], x["operation"]) for x in plugin["operations"]}
    assert len(routes) == 24 and len(declared) == 120
    assert sum(key.startswith("choices:paas_") for _, key in declared) == 72
    assert max(len(r["routes"]) for r in routes.values()) <= 16
    # Only approve the exact shop routes exercised below, even when other
    # resources request identically named grants.
    requested = {
        "product": {"sku_products", "scopeCode_store_storeViews"},
        "order": {"id_orders", "id_orders_items"},
        "shipment": {"id_orders_number", "id_shipments"},
        "invoice": {"id_invoices_number"},
        "creditmemo": {"id_creditmemos"},
        "category": {"id_categories_list", "afterId_categories_list"},
        "customer": {"id_customerGroups_search", "id_customers_search"},
        "storeview": {"code_store_storeViews"},
        "inventory": {"id_inventory_stocks"},
        "attribute": {"attributeCode_products_attributes"},
        "taxclass": {"id_taxClasses_search"},
    }
    grants = []
    for k, kind in routes.items():
        for key, d in kind["routes"].items():
            assert d["connection"] in ("paas", "saas") and d["when"]["operation"]
            if d["connection"] == "paas":
                assert d["path"].startswith("/rest/") and key.startswith("paas_")
                resource = k.split("@")[0].split(".")[-1]
                if key[5:] in requested.get(resource, set()):
                    grants.append(dict(kind=k, operation="choices:" + key, approved=True))
            else:
                assert key.startswith("saas_") and d["path"].startswith("/V1/") and "inherit" not in d
    assert len(grants) == sum(map(len, requested.values()))

    def approve(ops):
        bench.call("PluginService/SetPluginActivation", package=plugin["package"], version=plugin["version"],
                   installation=plugin["installation"], enabled=True, acknowledgeUnsigned=True,
                   approvedTypes=[shop_type], operations=ops)

    def lookup(resource="product", field="sku", operation="product.get", continuation="", **parents):
        return bench.call("PluginService/LookupPluginChoices", flowId=flow["id"],
                          kind=bench.node(plugin, "adobecommerce." + resource), credentialId=account,
                          field=field, parents=dict(parents, operation=operation), continuation=continuation)

    def refused(**kwargs):
        try:
            lookup(**kwargs)
        except RuntimeError as error:
            assert "Check lookup approval" in str(error) or "literal parent" in str(error), error
            return
        raise AssertionError("Unexpected lookup approval")

    existing = {p["sku"] for p in shop("products?searchCriteria%5BpageSize%5D=100&fields=items%5Bsku%5D")["items"]}
    for i in range(13, 32):
        sku = f"PICK-{i:02}"
        if sku not in existing:
            row = dict(sku=sku, name=f"Picker product {i}", price=i, type_id="simple",
                       attribute_set_id=4, status=1, visibility=4, weight=1)
            assert shop("products", {"product": row})["sku"] == sku
    outlet()
    approve([])
    refused()
    approve(grants)
    first = lookup()
    second = lookup(continuation=first["continuation"])
    assert len(first["choices"]) == 25 and second["choices"]
    ids = [r["value"] for r in first["choices"] + second["choices"]]
    assert len(ids) == len(set(ids)) and len(ids) >= 31
    refused(continuation=first["continuation"], scopeCode="all")
    refused(operation="product.list")
    refused(scopeCode="{{ $json.store }}")
    for code in ("default", "/", "all"):
        assert len(lookup(scopeCode=code)["choices"]) == 25
    scoped = lookup(scopeCode="outlet")
    scoped_page = lookup(scopeCode="outlet", continuation=scoped["continuation"])
    sku = "PICK-26"
    for page, label in ((second, "Picker product 26"), (scoped_page, "Outlet product 26")):
        assert [c["label"] for c in page["choices"] if c["value"] == sku] == [label]
    config = dict(credential=account, resource="product", operation="product.get", sku=sku)
    status, rows, error = bench.run(bench.node(plugin, "adobecommerce.product"), dict(config, scopeCode="outlet"))
    assert status == "succeeded" and rows[0]["name"] == "Outlet product 26", error
    keep = []
    status, rows, error = bench.run(bench.node(plugin, "adobecommerce.product"), config, keep=keep,
                                   name="Adobe Commerce · Get a product")
    assert status == "succeeded" and rows[0]["sku"] == sku and rows[0]["name"] == "Picker product 26", error
    (bench.STATE / "flow").write_text(keep[0])
    orders = lookup("order", "id", "order.get", idType="entity")["choices"]
    numbers = lookup("shipment", "id", "shipment.create", idType="increment")["choices"]
    assert orders[0]["label"] == numbers[0]["value"]
    assert str(shop("orders/" + orders[0]["value"])["increment_id"]) == numbers[0]["value"]
    assert lookup("category", "id", "category.get")["choices"]
    assert lookup("category", "afterId", "category.move", parentId="1")["choices"]
    assert lookup("order", "id", "orderItem.get")["choices"]
    assert lookup("shipment", "id", "shipment.get", idType="standard")["choices"]
    assert lookup("invoice", "id", "invoice.get", idType="increment")["choices"]
    assert lookup("creditmemo", "id", "creditMemo.get", idType="entity")["choices"]
    assert lookup("attribute", "attributeCode", "productAttribute.get")["choices"]
    assert lookup("inventory", "id", "stock.get")["choices"]
    assert lookup("taxclass", "id", "taxClass.get")["choices"]
    assert "outlet" in [c["value"] for c in lookup(field="scopeCode")["choices"]]
    assert lookup("customer", "id", "customerGroup.get")["choices"]
    customer = shop("customers", dict(customer=dict(email=f"picker-{secrets.token_hex(4)}@example.test",
                                                    firstname="Ada", lastname="Example")))
    try:
        key = str(customer["id"])
        choices = lookup("customer", "id", "customer.get")["choices"]
        assert {"value": key, "label": key} in choices
    finally:
        shop(f"customers/{customer['id']}", method="DELETE")
    assert lookup("storeview", "code", "storeView.getByCode")["choices"]
    approve([g for g in grants if g["operation"] != "choices:paas_sku_products"])
    refused()
    assert bench.run(bench.node(plugin, "adobecommerce.product"), config)[0] == "succeeded"
    approve([g for g in grants if g["kind"] == bench.node(plugin, "adobecommerce.product")])
    return dict(routes=len(declared), shopGrants=len(grants), distinct=len(ids), selected=sku,
                order=orders[0]["value"], number=numbers[0]["value"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks are active.")
    candidate, = [p for p in bench.call("PluginService/ListPlugins")["plugins"]
                  if p["package"] == "adobe-commerce" and p["version"] == sys.argv[1]]
    print(json.dumps(verify(candidate), indent=2))
