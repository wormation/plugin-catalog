"""Opt-in Adobe sandbox checks. Never merge linked runs into release evidence."""
import csv
import io
import json
import re
import secrets
import time
from urllib.parse import urlsplit

import bench


class Sandbox:
    def __init__(self, flow, credential, digest, *, installed=None):
        if not __debug__:
            raise RuntimeError("Run without -O so the checks are active")
        origin = urlsplit(credential["publicMeta"]["origin"])
        if origin.scheme != "https" or not re.fullmatch(
                r"[a-z0-9]+-sandbox\.api\.commerce\.adobe\.com", origin.netloc):
            raise ValueError("An Adobe Commerce sandbox is required")
        self.account = credential["id"]
        self.flow = flow["id"]
        self.digest = digest
        self.installed = installed
        self.start, = [n["id"] for n in flow["nodes"] if n["type"] == "trigger.start"]
        if installed:
            assert installed["package"] == "adobe-commerce" and installed["digest"] == digest
            assert credential["type"] in {c["id"] for c in installed["credentialRequests"]}
        else:
            assert credential["type"].startswith("plugin:devlink.adobe-commerce.saas:")
        assert any(n["type"] in (self.kind("api"), self.kind("product")) and
                   json.loads(n["configJson"]).get("credential") == self.account for n in flow["nodes"])
        self.check_digest()
        self.calls = []

    def check_digest(self):
        if not self.installed:
            link, = [p for p in bench.call("PluginService/ListDevPlugins")["links"]
                     if p["package"] == "adobe-commerce"]
            assert link["compileStatus"] == "ready" and link["digest"] == self.digest

    def kind(self, resource):
        name = "adobecommerce." + resource.lower()
        return bench.node(self.installed, name) if self.installed else "devlink.adobe-commerce." + name

    def run(self, op, items=None, **options):
        group = op.split(".")[0]
        resource = {"companyRole": "company", "companyCredit": "company",
                    "eventProvider": "event"}.get(group, group)
        config = dict(options, credential=self.account, operation=op, resource=resource)
        draft = dict(id=self.flow, name="Commerce sandbox verification",
                     nodes=[dict(id=self.start, type="trigger.start"),
                            dict(id="step", type=self.kind(resource), configJson=json.dumps(config))],
                     edges=[{"from": self.start, "to": "step"}])
        status, rows, error = bench.execute(draft, items)
        if status != "succeeded":
            code = re.search(r"Magento API error (\d+)", error)
            raise RuntimeError(f"{op}: {status}, HTTP {code[1] if code else 'unknown'}")
        print(op, "succeeded", len(rows), "rows", flush=True)
        return rows

    def find(self, group, key, value):
        columns = "sku,name,status,price" if group == "product" else f"id,{key}"
        page, = self.run(group + ".list", filters=f"{key}={value}", pageSize=2,
                         fields=f"items[{columns}],total_count", outputMode="raw")
        if page["total_count"] == 0:
            assert not page.get("items")
            return None
        assert page["total_count"] == 1
        row, = page["items"]
        assert row[key] == value
        return row

    def company(self):
        tag = "w447" + secrets.token_hex(8)
        user = f"{tag}@example.test"
        email = f"company-{user}"
        print("Synthetic fixture:", tag, flush=True)

        def customer():
            return self.find("customer", "email", user)

        def company():
            return self.find("company", "company_email", email)

        assert not customer() and not company()
        try:
            self.run("customer.create", data=json.dumps(dict(email=user, firstname="Demo", lastname=tag)))
            admin = customer()["id"]
            data = dict(company_name=tag, legal_name=tag, company_email=email, status=1,
                        street=["10 Demo St"], city="Boston", country_id="US", region_id=32,
                        postcode="02108", telephone="6175550100", customer_group_id=1,
                        super_user_id=admin)
            created, = self.run("company.create", data=json.dumps(data))
            key = str(company()["id"])
            assert str(created["id"]) == key
            original, = self.run("company.get", id=key)
            assert original["company_name"] == tag and original["super_user_id"] == admin
            self.run("company.update", id=key, data=json.dumps({"legal_name": tag + " Updated"}))
            updated, = self.run("company.get", id=key)
            assert updated["legal_name"] == tag + " Updated" and updated["company_email"] == email
            print("Company creation and update verified")
            self.credit(key, tag)
        finally:
            record = company()
            if record:
                key = str(record["id"])
                current, = self.run("company.get", id=key)
                assert current["company_name"] == tag and current["company_email"] == email
                assert current["super_user_id"] == customer()["id"]
                self.run("company.delete", id=key)
                assert not company()
            record = customer()
            if record:
                self.run("customer.delete", id=str(record["id"]))
                assert not customer()
            print("Synthetic company and customer absent")

    def credit(self, company, tag):
        def read():
            profile, = self.run("companyCredit.get", id=company)
            assert str(profile["company_id"]) == company
            return profile

        original = read()
        assert original["balance"] == 0
        for action, expected in [("increase", 1), ("decrease", 0)]:
            result, = self.run("companyCredit." + action, id=str(original["id"]), amount="1",
                               creditOperationType="2", currency=original["currency_code"],
                               comment=tag + action, confirm=True)
            profile = read()
            assert result["result"] is True and profile["id"] == original["id"]
            assert profile["balance"] == expected
            assert profile["available_limit"] == original["available_limit"] + expected
            history = self.run("companyCredit.history", id=company, pageSize=20)
            entry, = [r for r in history if r["company_credit_id"] == original["id"]
                      and json.loads(r["comment"]).get("custom") == tag + action]
            assert entry["type"] == 2 and entry["balance"] == expected
            assert entry["amount"] == (1 if action == "increase" else -1)
            print("Verified credit balance and history:", expected)
        assert profile == original

    def reads(self):
        first, = self.run("product.list", fields="items[sku],total_count", pageSize=1)
        assert first["sku"]
        roles = self.run("companyRole.list", fields="items[id],total_count", pageSize=2)
        assert roles and len({r["id"] for r in roles}) == len(roles)
        role, = self.run("companyRole.get", id=str(roles[0]["id"]))
        assert role["id"] == roles[0]["id"] and role["role_name"]
        config, = self.run("event.checkConfiguration")
        assert config["status"] == "ok" and config["provider_id_valid"]
        assert config["technical_service_account_can_connect_to_io_events"]
        events = self.run("event.supportedList")
        assert events and all(r["name"] for r in events)
        providers = self.run("eventProvider.list")
        key = providers[0]["provider_id"]
        assert key and self.run("eventProvider.get", id=key) == [providers[0]]
        assert key in self.lookup("event", "id", operation="eventProvider.get")

    def verify(self):
        self.check_digest()
        self.reads()
        self.webhook()
        for mode in ("items", "data", "csv"):
            self.product(mode)
        self.company()
        self.check_digest()
        print("Sandbox checks passed:", "installed" if self.installed else "linked", self.digest)

    def pickers(self):
        self.check_digest()
        forms = bench.call("FlowService/ListNodeTypes")["types"]
        results = {}
        for node in forms:
            if self.installed:
                if node["type"] not in self.installed["kinds"]:
                    continue
            elif not node["type"].startswith("devlink.adobe-commerce.adobecommerce."):
                continue
            resource = node["type"].split("@")[0].split(".")[-1]
            for name, route in json.loads(node["configSchemaJson"]).get("lookups", {}).items():
                if route["connection"] != "saas":
                    continue
                assert name.startswith("saas_") and route["path"].startswith("/V1/")
                parents = {k: values[0] for k, values in route["when"].items()}
                if route["target"] == "afterId":
                    parents["parentId"] = "1"
                try:
                    values = self.lookup(resource, route["target"], **parents)
                    result = "nonempty" if values and all(values) else "empty"
                except RuntimeError:
                    result = "error"
                results[resource + "." + name] = result
        assert len(results) == 48
        self.check_digest()
        return results

    def lookup(self, resource, field, **parents):
        if len(self.calls) == 30:
            time.sleep(max(0, self.calls.pop(0) + 61 - time.monotonic()))
        self.calls.append(time.monotonic())
        response = bench.call("PluginService/LookupPluginChoices", flowId=self.flow, kind=self.kind(resource),
                              credentialId=self.account, field=field, parents=parents)
        return [r["value"] for r in response.get("choices", [])]

    def webhook(self):
        tag = "w447_" + secrets.token_hex(8)
        method = "observer.catalog_product_save_before"
        assert method in {r["name"] for r in self.run("webhook.supportedList")}
        hook = dict(hook_name=tag, batch_name=tag, webhook_method=method, webhook_type="before",
                    method="POST", url="https://wormation.invalid/" + tag, required=False,
                    fields=[{"name": "data.product.sku"}],
                    rules=[dict(field="data.product.sku", operator="equal", value=tag)])

        def matching():
            return [r for r in self.run("webhook.list") if r["hook_name"] == tag]

        assert not matching()
        try:
            self.run("webhook.subscribe", data=json.dumps(hook))
            record, = matching()
            assert all(record[k] == hook[k] for k in ("batch_name", "webhook_method", "webhook_type", "url"))
            assert self.run("webhook.get", hookName=tag) == [record]
            assert tag in self.lookup("webhook", "hookName", operation="webhook.get")
        finally:
            matches = matching()
            if matches:
                row, = matches
                assert row["batch_name"] == tag and row["webhook_method"] == method
                self.run("webhook.unsubscribe", hookName=tag)
                assert not matching()
        print("Webhook persisted, picked, read and removed")

    def product(self, mode):
        sku = "W447-" + secrets.token_hex(8).upper()
        row = dict(sku=sku, attribute_set_code="Default", product_type="simple", name="Wormation Test, " + sku,
                   price="13.45", product_online="2", visibility="Not Visible Individually", weight="1")

        def read():
            return self.find("product", "sku", sku)

        print("Synthetic SKU:", sku, flush=True)
        assert not read()
        try:
            if mode == "csv":
                buf = io.StringIO()
                writer = csv.DictWriter(buf, fieldnames=list(row))
                writer.writeheader()
                writer.writerow(row)
                self.run("import.csv", csvData=buf.getvalue())
            elif mode == "data":
                self.run("import.json", importSource="data", data=json.dumps([row]))
            else:
                assert mode == "items"
                self.run("import.json", importSource="items", items=[row])
            product = read()
            assert product["name"] == row["name"] and product["status"] == 2 and float(product["price"]) == 13.45
            assert self.run("product.get", sku=sku)[0]["name"] == row["name"]
        finally:
            product = read()
            if product:
                assert product["name"] == row["name"]
                self.run("rest.request", method="DELETE", path="V1/products/" + sku)
                assert not read()
        print(mode, "disabled product verified and removed")
