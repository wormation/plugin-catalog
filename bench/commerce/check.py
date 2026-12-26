"""Rehearse the Commerce node on the disposable shop. See bench/README.md."""
import argparse
import base64
from email.parser import Parser
import hashlib
import json
import re
import secrets
import subprocess
from pathlib import Path
from urllib.parse import urlencode

import bench


REMOVED_IN_V4 = {
    "creditMemo.cancel", "website.update", "website.delete", "storeGroup.update",
    "storeGroup.delete", "storeView.update", "storeView.delete", "invoice.void",
}


def inventory(source, schema, *, major):
    """Compare the Rust operation catalog with the installed selector, including duplicates."""
    catalog = source.split("pub const OPERATIONS:", 1)[1].split("\n];", 1)[0]
    ids = re.findall(r'op!\(\s*"([^"]+)"', catalog)
    fields = {f["name"]: f for f in schema["fields"]}
    choices = fields["operation"]["options"]
    resources = {o["value"] for o in fields["resource"]["options"]}
    if len(resources) != len(fields["resource"]["options"]):
        raise ValueError("Duplicate resource ID")
    by_id = {}
    for choice in choices:
        resource, = choice["parents"]
        if resource not in resources or choice["value"] in by_id:
            raise ValueError(f"Invalid operation choice: {choice}")
        by_id[choice["value"]] = resource
    expected = {3: 159, 4: 151}.get(major)
    legacy = REMOVED_IN_V4 if major == 3 else set()
    if len(ids) != expected or len(resources) != 24 or REMOVED_IN_V4.intersection(ids) != legacy:
        raise ValueError(f"Review v{major} inventory: {len(ids)} operations, {len(resources)} resources")
    if len(ids) != len(set(ids)) or set(ids) != set(by_id) or set(by_id.values()) != resources:
        raise ValueError(f"Operation catalog mismatch or duplicates: {set(ids) ^ set(by_id)}")
    return by_id


def check_v4_upgrade(previous_schema, operations):
    """Keep the exact v3.1 operation-to-resource mapping except for the eight removals."""
    selector, = [f for f in previous_schema["fields"] if f["name"] == "operation"]
    previous = {}
    for choice in selector["options"]:
        resource, = choice["parents"]
        previous[choice["value"]] = resource
    if len(previous) != 159 or len(selector["options"]) != 159 or not REMOVED_IN_V4 <= previous.keys():
        raise ValueError("Unexpected v3.1 operation selector")
    if operations != {op: resource for op, resource in previous.items() if op not in REMOVED_IN_V4}:
        raise ValueError("Unexpected change to retained operation IDs or resources")


def shop(path, data=None, method=None):
    """Only the disposable Mage-OS shop. Never pass an access token in argv."""
    host = "commerce.bench.test"
    args = ["curl", "-q", "-fsS", "--noproxy", "*", "--max-time", "30", "--cacert", bench.STATE / "tls/ca.crt",
            "--resolve", f"{host}:18443:127.0.0.1", "-H", "@-"]
    if method:
        args += ["-X", method]
    if data is not None:
        args += ["--json", json.dumps(data)]
    token = (bench.STATE / "co-token").read_text().strip()
    return json.loads(bench.sh(*args, f"https://{host}:18443/rest/V1/{path}",
                              stdin=f"Authorization: Bearer {token}\n"))


def seed():
    rows = []
    existing = {p["sku"]: p for p in shop("products?searchCriteria%5BpageSize%5D=100&fields=items%5Bsku,name,price%5D")["items"] or []}
    for n in range(1, 13):
        row = dict(sku=f"DEMO-{n:02}", name=f"Demo product {n}", price=20 - n)
        if row["sku"] in existing:
            assert existing[row["sku"]] == row
            rows.append(row)
            continue
        product = dict(row, type_id="simple", attribute_set_id=4, status=1, visibility=4, weight=1,
                       extension_attributes={"stock_item": {"qty": 100, "is_in_stock": True}})
        result = shop("products", {"product": product})
        assert result["sku"] == row["sku"]
        rows.append(row)
    return rows[::-1]


def order(qty=1, *, payment="checkmo"):
    """Create an independent guest order with a local bench payment method."""
    if payment not in ("checkmo", "wormation_test"):
        raise ValueError("Only disposable bench payments are allowed")
    cart = shop("guest-carts", {})
    prefix = f"guest-carts/{cart}/"
    shop(prefix + "items", {"cartItem": {"sku": "DEMO-01", "qty": qty, "quote_id": cart}})
    address = dict(firstname="Ada", lastname="Example", email="ada@example.test",
                   street=["10 Demo St"], city="Boston", country_id="US", region_id=32,
                   postcode="02108", telephone="6175550100")
    shop(prefix + "shipping-information", {"addressInformation": {
        "shipping_address": address, "billing_address": address,
        "shipping_carrier_code": "flatrate", "shipping_method_code": "flatrate"}})
    return shop(prefix + "payment-information", dict(email=address["email"], billingAddress=address,
                                                     paymentMethod={"method": payment}))


def reads(check, order_id, shipment_id):
    """Use known keys from the clean shop; do not treat an arbitrary 200 as a pass."""
    def contains(op, key, value=None, **config):
        check(op, f"row with {key}" + ("" if value is None else f"={value}"),
              lambda rows: any(key in r and (value is None or str(r[key]) == str(value)) for r in rows),
              **config)

    for prefix, code in [("website", "base"), ("storeGroup", "main_website_store"), ("storeView", "default")]:
        for action, config in [("list", {}), ("get", {"id": "1"}), ("search", {"query": code}),
                               ("getByCode", {"code": code})]:
            contains(f"{prefix}.{action}", "code", code, **config)
    for op in ["website.storeGroups", "website.defaultStoreGroup", "website.storeViews",
               "storeGroup.storeViews", "storeGroup.defaultStoreView", "storeView.config"]:
        contains(op, "id", 1, id="1")
    contains("storeGroup.rootCategory", "id", 2, id="1")
    contains("storeView.active", "code", "default")
    contains("storeConfig.list", "code", "default")
    contains("store.resolve", "store_code", "default", code="default")
    contains("store.hierarchy", "store_code", "default", layout="view", includeConfig=True)
    contains("rest.request", "code", "base", path="V1/store/websites")
    contains("module.list", "module", "Magento_Catalog")
    contains("country.get", "id", "US", code="US")
    contains("region.list", "code", "MA", code="US")
    contains("country.list", "id", "US")
    contains("currency.info", "base_currency_code", "USD")
    contains("category.tree", "id", 2)
    contains("category.get", "id", 2, id="2")
    contains("categoryAttribute.get", "attribute_code", "is_active", attributeCode="is_active")
    contains("categoryAttribute.options", "label", attributeCode="is_active")
    contains("customerGroup.get", "id", 1, id="1")
    check("product.media", "no media on demo SKU", lambda rows: not rows, sku="DEMO-01")
    contains("productAttribute.get", "attribute_code", "name", attributeCode="name")
    contains("attributeSet.get", "attribute_set_id", 4, id="4")
    contains("stock.get", "stock_id", 1, id="1")
    contains("stock.resolve", "stock_id", 1, salesChannelCode="base")
    contains("taxClass.get", "class_id", 2, id="2")
    for prefix, field in {
        "locale": "locale", "timezone": "timezone", "category": "id", "customerGroup": "code",
        "productType": "name", "productLinkType": "code", "productAttribute": "attribute_code",
        "categoryAttribute": "attribute_code", "productAttributeType": "label", "attributeSet": "attribute_set_id",
        "stock": "stock_id", "source": "source_code", "sourceSelectionAlgorithm": "code", "taxClass": "class_id",
        "orderState": "state", "orderStatus": "status", "cart": "id",
    }.items():
        contains(f"{prefix}.list", field)
    placed = shop(f"orders/{order_id}")
    contains("order.get", "entity_id", order_id, id=placed["increment_id"], idType="increment")
    contains("order.list", "entity_id", order_id, filters=f"entity_id={order_id}")
    contains("order.search", "entity_id", order_id, query=placed["increment_id"])
    contains("order.latest", "entity_id", order_id)
    contains("order.getStatus", "status", placed["status"], id=str(order_id))
    contains("orderItem.list", "order_id", order_id, orderId=str(order_id))
    contains("orderItem.get", "order_id", order_id, id=str(placed["items"][0]["item_id"]))
    contains("shipment.list", "entity_id", shipment_id, orderId=str(order_id))
    contains("shipment.comments", "comment", "Packed", id=str(shipment_id))
    cart = str(shop("carts", {}))
    contains("cart.get", "id", cart, id=cart)
    contains("cart.totals", "grand_total", 0, id=cart)
    # checkmo does not create gateway transactions.
    check("transaction.list", "empty offline transactions", lambda r: not r, orderId=str(order_id))


def mail(check, resource, key, recipient="ada@example.test"):
    directory = "/var/local/commerce-mail"
    subject = {"order": "order confirmation", "invoice": "Invoice for", "shipment": "has shipped",
               "creditMemo": "Credit memo for", "customer": "Please confirm"}[resource]

    def messages():
        return set(bench.compose("exec", "-T", "commerce", "ls", directory).splitlines())

    before = messages()

    def delivered(rows):
        name, = messages() - before
        message = Parser().parsestr(bench.compose("exec", "-T", "commerce", "cat", f"{directory}/{name}"))
        return rows[0]["result"] is True and recipient in message["To"] and subject in message["Subject"]

    action = "confirm" if resource == "customer" else "sendEmail"
    check(f"{resource}.{action}", f"one local message: {subject}", delivered, id=str(key))


def confirmation(check):
    email = f"confirmation-{secrets.token_hex(4)}@example.test"
    customer = shop("customers", dict(customer=dict(email=email, firstname="Ada", lastname="Example"),
                                      password="Demo!1" + secrets.token_hex(12)))
    mail(check, "customer", customer["id"], email)
    shop(f"customers/{customer['id']}", method="DELETE")


def save_document(check, resource, path, key, field, value):
    endpoint = f"{path}/{key}"
    current = shop(endpoint)
    payload = {k: current[k] for k in ("entity_id", "order_id", "increment_id", "store_id", "state", "status")
               if k in current}
    payload[field] = value
    check(resource + ".save", f"persisted {field}", lambda r:
          str(r[0]["entity_id"]) == str(key) and shop(endpoint).get(field) == value, data=json.dumps(payload))


def repository_order(check, source_id):
    address = shop(f"orders/{source_id}")["billing_address"]
    address.pop("entity_id")
    address.pop("parent_id")
    item = dict(sku="DEMO-01", name="Demo product 1", qty_ordered=1, price=19,
                product_id=shop("products/DEMO-01")["id"], product_type="simple")
    payload = dict(increment_id="B" + secrets.token_hex(4), store_id=1, status="pending", state="new",
                   customer_email="demo@example.test", customer_is_guest=1, items=[item],
                   base_currency_code="USD", order_currency_code="USD", grand_total=19,
                   base_grand_total=19, billing_address=address, is_virtual=1, payment={"method": "checkmo"})
    created = check("order.create", "repository order stored", lambda r:
                    shop(f"orders/{r[0]['entity_id']}")["increment_id"] == payload["increment_id"],
                    data=json.dumps(payload))[0]
    key = str(created["entity_id"])
    address = shop(f"orders/{key}")["billing_address"]
    address["city"] = "Cambridge"
    check("order.updateAddress", "billing city changed", lambda r:
          shop(f"orders/{key}")["billing_address"]["city"] == "Cambridge", id=key, data=json.dumps(address))
    save_document(check, "order", "orders", key, "customer_note", "Test order")


def catalog(check):
    name = "Books " + secrets.token_hex(4)
    parent = shop("categories", {"category": dict(name=name, parent_id=2, is_active=True)})
    child = check("category.create", "child category exists", lambda r: shop(
        f"categories/{r[0]['id']}")["name"] == name + " A",
        data=json.dumps(dict(name=name + " A", parent_id=2, is_active=True)))[0]
    key = str(child["id"])
    path = f"categories/{key}"
    check("category.update", "new name", lambda r: shop(path)["name"] == name + " B",
          id=key, data=json.dumps(dict(name=name + " B")))
    check("category.move", "new parent", lambda r: shop(path)["parent_id"] == parent["id"],
          id=key, parentId=str(parent["id"]))
    link = dict(id=key, sku="DEMO-01")
    for action, position in [("assignProduct", 1), ("updateProduct", 2)]:
        check("category." + action, f"position {position}", lambda r: any(
            row["sku"] == link["sku"] and row["position"] == position for row in shop(path + "/products")),
            **link, position=str(position))
    check("category.products", "linked product", lambda r: r[0]["sku"] == link["sku"], id=key)
    check("category.removeProduct", "no linked products", lambda r: shop(path + "/products") == [], **link)
    check("category.delete", "child removed from tree", lambda r: not shop(
        f"categories/{parent['id']}").get("children"), id=key)
    shop(f"categories/{parent['id']}", method="DELETE")

    email = f"demo-{secrets.token_hex(5)}@example.test"
    customer = check("customer.create", "email stored", lambda r: shop(
        f"customers/{r[0]['id']}")["email"] == email,
        data=json.dumps(dict(email=email, firstname="Ada", lastname="Example")))[0]
    key = str(customer["id"])
    check("customer.update", "first name changed", lambda r: shop(f"customers/{key}")["firstname"] == "Bea",
          id=key, data='{"firstname":"Bea"}')
    for op, config in [("get", dict(id=key)), ("list", dict(filters=f"email={email}")), ("search", dict(query=email))]:
        check(f"customer.{op}", "updated demo customer", lambda r: len(r) == 1 and
              r[0]["email"] == email and r[0]["firstname"] == "Bea", **config)
    check("customer.delete", "email available again", lambda r: shop(
        "customers/isEmailAvailable", {"customerEmail": email}) is True, id=key)


def comments(check, resource, path, key):
    check(resource + ".addComment", "comment persisted", lambda r: any(
        c["comment"] == "Checked" for c in shop(f"{path}/{key}/comments")["items"]),
        id=str(key), comment="Checked")
    check(resource + ".comments", "comment read back", lambda rows: any(
        c["comment"] == "Checked" for c in rows), id=str(key))


def label(check, shipment_id):
    """The operation retrieves a stored label. Give the shipment a printable ZPL label."""
    shipment = shop(f"shipment/{shipment_id}")
    text = f"^XA^FO50,50^A0N,40,40^FDTEST ONLY - {shipment['increment_id']}^FS^XZ"
    shop("shipment/", {"entity": dict(entity_id=shipment_id, order_id=shipment["order_id"],
                                      shipping_label=text)})
    encoded = base64.b64encode(text.encode()).decode()
    assert shop(f"shipment/{shipment_id}")["shipping_label"] == encoded
    check("shipment.label", "stored ZPL and shipment ID match",
          lambda rows: rows == [{"shipmentId": int(shipment_id), "label": encoded}], id=str(shipment_id))


def paid_invoice(key):
    """Import a capture notification into Sales. No gateway credentials or online calls."""
    reference = "demo-" + secrets.token_hex(8)
    invoice = bench.compose("exec", "-T", "-u", "www-data", "commerce", "php", "-r", r'''
        require "app/bootstrap.php";
        $objects = Magento\Framework\App\Bootstrap::create(BP, $_SERVER)->getObjectManager();
        $objects->get(Magento\Framework\App\State::class)->setAreaCode("adminhtml");
        $orders = $objects->get(Magento\Sales\Api\OrderRepositoryInterface::class);
        $order = $orders->get((int)$argv[1]);
        $payment = $order->getPayment();
        $payment->setMethod("paypal_express")->setTransactionId($argv[2])
                ->registerCaptureNotification($order->getBaseGrandTotal());
        $orders->save($order);
        echo $payment->getCreatedInvoice()->getId();
    ''', str(key), reference)
    prefix = "searchCriteria[filter_groups][0][filters][0]"
    query = urlencode({prefix + "[field]": "order_id", prefix + "[value]": key})
    capture, = [t for t in shop(f"transactions?{query}")["items"]
                if t["txn_id"] == reference and t["order_id"] == key and t["txn_type"] == "capture"]
    return int(invoice), capture


def invoice_refund(check, *, full=False):
    # Separate orders: never replay a failed or uncertain refund.
    key = int(order(qty=1 if full else 2))
    invoice, capture = paid_invoice(key)
    check("transaction.get", "persisted capture, transaction and order match",
          lambda rows: rows == [capture], id=str(capture["transaction_id"]))
    placed = shop(f"orders/{key}")
    item, = placed["items"]
    assert item["qty_invoiced"] == (1 if full else 2) and placed["total_paid"] == placed["grand_total"]
    total = placed["grand_total"] if full else item["price"]
    settings = {} if full else dict(items=json.dumps([{"order_item_id": item["item_id"], "qty": 1}]),
                                    arguments='{"shipping_amount":0}')

    def verified(rows):
        result, = rows
        memo = shop(f"creditmemo/{result['creditMemoId']}")
        line, = memo["items"]
        updated = shop(f"orders/{key}")
        return (result["invoiceId"] == invoice and memo["invoice_id"] == invoice and
                memo["order_id"] == key and line["order_item_id"] == item["item_id"] and
                line["qty"] == updated["items"][0]["qty_refunded"] == 1 and
                memo["grand_total"] == updated["total_refunded"] == updated["total_offline_refunded"] == total and
                shop(f"invoices/{invoice}")["base_total_refunded"] == total)

    check("invoice.refund", f"offline refund of one unit, total {total}, verified on memo, order and invoice",
          verified, id=str(invoice), confirm=True, online=False, **settings)


def cancel_memo(check, record):
    """Try cancellation once on an open memo. Never reuse a posted refund."""
    key = int(order())
    invoice = int(shop(f"order/{key}/invoice", {"capture": False}))
    memo = int(bench.compose("exec", "-T", "-u", "www-data", "commerce", "php", "-r", r'''
        require "app/bootstrap.php";
        $objects = Magento\Framework\App\Bootstrap::create(BP, $_SERVER)->getObjectManager();
        $objects->get(Magento\Framework\App\State::class)->setAreaCode("adminhtml");
        $invoice = $objects->get(Magento\Sales\Api\InvoiceRepositoryInterface::class)->get((int)$argv[1]);
        $memo = $objects->get(Magento\Sales\Model\Order\CreditmemoFactory::class)->createByInvoice($invoice);
        $memo->setState(Magento\Sales\Model\Order\Creditmemo::STATE_OPEN);
        $objects->get(Magento\Sales\Api\CreditmemoRepositoryInterface::class)->save($memo);
        echo $memo->getId();
    ''', str(invoice)))

    def snapshot():
        doc = shop(f"creditmemo/{memo}")
        placed = shop(f"orders/{key}")
        billed = shop(f"invoices/{invoice}")
        assert doc["entity_id"] == memo and doc["order_id"] == billed["order_id"] == key
        assert doc["invoice_id"] == billed["entity_id"] == invoice
        assert doc["grand_total"] == billed["grand_total"] == placed["grand_total"] == 24
        return dict(state=doc["state"], orderRefunded=placed.get("total_refunded") or 0,
                    invoiceRefunded=billed.get("base_total_refunded") or 0)

    record["before"] = snapshot()
    assert record["before"] == dict(state=1, orderRefunded=0, invoiceRefunded=0)

    def verified(rows):
        record["readBack"] = snapshot()
        return (len(rows) == 1 and rows[0].get("creditMemoId") == memo and rows[0].get("result") is True and
                record["readBack"] == dict(state=3, orderRefunded=0, invoiceRefunded=0))

    try:
        check("creditMemo.cancel", "open memo becomes canceled without a refund",
              verified, id=str(memo), confirm=True)
    finally:
        if "readBack" not in record:
            record["readBack"] = snapshot()


def sales(check, *, full_refund=False):
    order_id = str(order())
    def state(expected):
        return lambda rows: shop(f"orders/{order_id}")["state"] == expected

    check("order.hold", "held order", state("holded"), id=order_id)
    check("order.unhold", "released order", state("new"), id=order_id)
    check("order.addComment", "comment saved",
          lambda rows: any(c["comment"] == "Warehouse" for c in shop(f"orders/{order_id}/comments")["items"]),
          comment="Warehouse", id=order_id)
    check("order.comments", "Warehouse comment", lambda rows: any(c["comment"] == "Warehouse" for c in rows),
          id=order_id)
    check("order.setStatus", "status history updated", lambda r: any(
        c["comment"] == "Review" and c["status"] == "pending" for c in shop(f"orders/{order_id}/comments")["items"]),
        id=order_id, status="pending", comment="Review")
    check("order.statusHistory", "pending status", lambda r: any(c["status"] == "pending" for c in r),
          id=order_id)
    check("order.cancel", "canceled order", state("canceled"), id=order_id)
    order_id = str(order())
    invoice = check("invoice.create", "offline invoice for demo order",
                    lambda rows: str(shop(f"invoices/{rows[0]['invoiceId']}")["order_id"]) == order_id,
                    id=order_id)[0]["invoiceId"]
    check("invoice.get", "invoice order", lambda r: str(r[0]["order_id"]) == order_id, id=str(invoice))
    check("invoice.list", "invoice in list", lambda r: str(r[0]["entity_id"]) == str(invoice), orderId=order_id)
    refund = check("order.refund", "offline credit memo for demo order",
                   lambda rows: str(shop(f"creditmemo/{rows[0]['creditMemoId']}")["order_id"]) == order_id,
                   id=order_id, confirm=True)[0]["creditMemoId"]
    check("creditMemo.get", "credit memo order", lambda r: str(r[0]["order_id"]) == order_id, id=str(refund))
    check("creditMemo.list", "memo in list", lambda r: str(r[0]["entity_id"]) == str(refund), orderId=order_id)
    comments(check, "invoice", "invoices", invoice)
    comments(check, "creditMemo", "creditmemo", refund)
    save_document(check, "invoice", "invoices", invoice, "discount_description", "Demo discount")
    save_document(check, "creditMemo", "creditmemo", refund, "discount_description", "Demo discount")
    mail(check, "invoice", invoice)
    mail(check, "creditMemo", refund)
    order_id = str(order())
    invoice = shop(f"order/{order_id}/invoice", {"capture": False})
    item = shop(f"orders/{order_id}")["items"][0]
    memo = dict(order_id=int(order_id), store_id=1, invoice_id=int(invoice),
                items=[dict(order_item_id=item["item_id"], qty=1, sku="DEMO-01",
                            base_row_total=19, row_total=19, base_price=19, price=19)],
                base_grand_total=19, grand_total=19, subtotal=19, base_subtotal=19)
    check("creditMemo.refund", "one product refunded offline, excluding shipping",
          lambda rows: shop(f"orders/{order_id}")["total_refunded"] == 19 and
          shop(f"creditmemo/{rows[0]['entity_id']}")["grand_total"] == 19,
          data=json.dumps(memo), confirm=True, online=False)
    invoice_refund(check, full=full_refund)


def failures(plugin, kind, account):
    for host, message in [("limit", "429"), ("down", "503"), ("commerce", "authorized")]:
        invalid = secrets.token_hex(16)
        cred = bench.credential(plugin, "access token", f"Error test {host}",
                                origin=f"https://{host}.bench.test", token=invalid)
        status, rows, error = bench.run(kind, dict(credential=cred, resource="product", operation="product.list"))
        assert status == "failed" and message in error and not rows and invalid not in error
    for resource, operation, settings, message in [
        ("order", "order.refund", {"id": "1"}, "Confirm financial action"),
        ("product", "product.get", {"sku": "UNKNOWN-DEMO-SKU"}, "404"),
    ]:
        status, rows, error = bench.run(kind, dict(settings, credential=account, resource=resource, operation=operation))
        assert status == "failed" and message in error and not rows, (operation, status)


def installed(bundle):
    """Allow only the PaaS credential. Never approve IMS or lookup grants here."""
    package = json.loads(bundle)
    manifest = package["manifest"]
    assert manifest["id"] == "adobe-commerce" and "adobecommerce.api" in manifest["kinds"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"]):
        raise ValueError("Expected a stable version")
    digest = hashlib.sha256(base64.b64decode(package["component"], validate=True)).hexdigest()
    plugins = bench.call("PluginService/ListPlugins").get("plugins", [])
    plugin = next((p for p in plugins if p["package"] == manifest["id"] and
                   p["version"] == manifest["version"]), None)
    if not plugin:
        plugin = bench.call("PluginService/UploadPlugin", manifestJson=json.dumps(manifest),
                            component=package["component"])["plugin"]
    assert plugin["digest"] == digest
    token_type, = [c["id"] for c in plugin["credentialRequests"] if "access token" in c["label"]]
    plugin = bench.call("PluginService/SetPluginActivation", package=plugin["package"],
                        version=plugin["version"], installation=plugin["installation"],
                        enabled=True, acknowledgeUnsigned=True, approvedTypes=[token_type])["plugin"]
    return plugin, bench.node(plugin, "adobecommerce.api")


def run(args):
    data = args.bundle.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    version = json.loads(data)["manifest"]["version"]
    if args.release_sha256 and digest != args.release_sha256:
        raise ValueError("Bundle digest differs from the reviewed release")

    def source(name):
        if args.release_sha256:
            return subprocess.check_output(["git", "-C", args.plugin, "show", f"v{version}:{name}"], text=True)
        return (args.plugin / name).read_text()

    if args.release_sha256 and not args.previous and not args.inventory_only:
        raise ValueError("Pass the reviewed previous release for the upgrade check")
    if args.previous:
        previous, old = installed(args.previous.read_bytes())
    plugin, kind = installed(data)
    types = bench.call("FlowService/ListNodeTypes")["types"]
    forms = {t["type"]: json.loads(t["configSchemaJson"]) for t in types
             if t["type"] in plugin["kinds"]}
    operations = inventory(source("src/ops/catalog.rs"), forms[kind], major=int(version.split(".")[0]))
    if args.previous and previous["version"] == "3.1.0" and version.startswith("4."):
        previous_form, = [t for t in types if t["type"] == old]
        check_v4_upgrade(json.loads(previous_form["configSchemaJson"]), operations)
    split = {r: bench.node(plugin, f"adobecommerce.{r.lower()}") for r in set(operations.values())}
    assert set(forms) == {kind, *split.values()}
    for r, k in split.items():
        selector, = [f for f in forms[k]["fields"] if f["name"] == "operation"]
        assert sorted(o["value"] for o in selector["options"]) == sorted(op for op, group in operations.items() if group == r)
    matrix = {key: dict(resource=value, status="untested") for key, value in operations.items()}
    for op, row in matrix.items():
        if row["resource"] in ("company", "purchaseOrderCart", "webhook", "event", "import"):
            row["requires"] = "Supporting edition or module absent from stock Mage-OS"
        elif op.endswith((".update", ".delete")) and row["resource"] in ("website", "storeView", "storeGroup"):
            row["requires"] = "Writable store routes"
        elif op in ("invoice.capture", "invoice.void"):
            row["requires"] = "Sandbox payment gateway"
        elif op == "creditMemo.cancel":
            row["requires"] = "Service supporting cancellation"
    report = dict(version=version, sha256=digest, source="release" if args.release_sha256 else "local",
                  wormation=bench.env()["WORMATION_VERSION"], operations=matrix,
                  service=bench.compose("exec", "-T", "-u", "www-data", "commerce", "php", "bin/magento", "--version"),
                  modules=shop("modules"))
    suffix = "inventory" if args.inventory_only else report["source"]
    if args.full_refund:
        suffix += "-full"
    report["validator"] = bench.compose(
        "exec", "-T", "commerce", "sha256sum",
        "vendor/mage-os/module-sales/Model/Order/Creditmemo/Validation/QuantityValidator.php",
    ).split()[0]
    path = bench.STATE / f"commerce-{version}-{suffix}.json"

    def save():
        path.write_text(json.dumps(report, indent=2) + "\n")

    save()
    print(f"{len(matrix)} operations; {path}", flush=True)
    if args.inventory_only:
        return
    sink = Path(__file__).with_name("sendmail")
    if bench.compose("exec", "-T", "commerce", "cat", "/usr/sbin/sendmail") != sink.read_text().strip():
        raise RuntimeError("Rebuild commerce with the bench mail sink before running checks")
    for command in [("config:set", "customer/create_account/confirm", "1"), ("cache:clean", "config")]:
        bench.compose("exec", "-T", "-u", "www-data", "commerce", "php", "bin/magento", *command)
    token = (bench.STATE / "co-token").read_text().strip()
    origin = "https://commerce.bench.test"
    account = bench.credential(plugin, "access token", f"Demo shop {version}", origin=origin, token=token)

    def check(op, expected, verify, **config):
        status, rows, error = bench.run(split[operations[op]], dict(config, resource=operations[op],
                                                   operation=op, credential=account))
        if token in error or token in json.dumps(rows):
            raise RuntimeError("Credential in result")
        row = matrix[op]
        row.update(status="failed", expected=expected, observed=error or f"{len(rows)} rows; {status}")
        row.setdefault("fixtures", []).append(config)
        save()
        passed = status == "succeeded" and verify(rows)
        if passed:
            row["status"] = "passed"
        save()
        if not passed:
            raise AssertionError(f"{op}: expected {expected}; {status}: {error}")
        return rows

    expected = seed()
    flow = json.loads(source("smoke.json"))
    assert flow["nodes"][1]["type"] == split["product"]
    assert "credential" not in json.loads(flow["nodes"][1]["configJson"])
    draft = bench.call("FlowService/SaveFlow", flow=flow, importDraft=True)["flow"]
    products, = [n for n in draft["nodes"] if n["id"] == "products"]
    settings = json.loads(products["configJson"])
    # Import can insert an unresolved reference; always bind the disposable account.
    settings.pop("credential", None)
    products["configJson"] = json.dumps(dict(settings, credential=account))
    draft = bench.call("FlowService/SaveFlow", flow=draft, expectedDraftVersion=draft["draftVersion"])["flow"]
    status, actual, error = bench.execute(draft, step="summary")
    assert status == "succeeded" and actual == expected, (status, error, len(actual))
    matrix["product.list"].update(status="passed", expected="12 demo products over 3 pages",
                                  observed="SKU, name and price match the sorted fixture")
    save()
    if args.previous:
        old_account = bench.credential(previous, "access token", "Previous demo shop", origin=origin, token=token)
        review, before, after, restored = bench.upgrade(old, dict(settings, credential=old_account), kind, account)
        assert before == after == restored == ("succeeded", expected, ""), review
        report["upgrade"] = f"{previous['version']} → {version} → restore, same 12 products"
        save()

    check("connection.test", "store views available", lambda rows: rows[0]["ok"])
    check("product.get", "first SKU", lambda rows: rows[0]["sku"] == "DEMO-01", sku="DEMO-01")
    for comment in (None, "Packed"):
        order_id = order()
        options = {} if comment is None else {"comment": comment}

        def verify_shipment(rows):
            shipment = shop(f"shipment/{rows[0]['shipmentId']}")
            assert str(shipment["order_id"]) == str(order_id) and shipment["items"][0]["sku"] == "DEMO-01"
            comments = shop(f"shipment/{shipment['entity_id']}/comments")
            return [c["comment"] for c in comments["items"]] == ([] if comment is None else [comment])

        result = check("shipment.create", "order, SKU and comments match GET",
                       verify_shipment, id=str(order_id), **options)
        shipment_id = result[0]["shipmentId"]
        check("shipment.get", "shipment for the demo order", lambda r: str(r[0]["order_id"]) == str(order_id),
              id=str(shipment_id))
    matrix["shipment.create"]["observed"] = "Read back two shipments: no comment and Packed"
    save()
    def read(*args, **config):
        try:
            check(*args, **config)
        except AssertionError as error:
            print(error, flush=True)

    reads(read, order_id, shipment_id)
    mail(check, "order", order_id)
    mail(check, "shipment", shipment_id)
    save_document(check, "shipment", "shipment", shipment_id, "total_weight", 3)
    label(check, shipment_id)
    repository_order(check, order_id)
    comments(check, "shipment", "shipment", shipment_id)
    tracks = f"shipment/{shipment_id}"
    check("shipment.addTrack", "tracking number stored",
          lambda r: shop(tracks)["tracks"][0]["track_number"] == "DEMO-123",
          id=str(shipment_id), carrierCode="custom", trackNumber="DEMO-123")
    track = shop(tracks)["tracks"][0]["entity_id"]
    check("shipment.deleteTrack", "tracking number removed", lambda r: not shop(tracks).get("tracks"),
          id=str(track))
    catalog(check)
    confirmation(check)
    failures(plugin, kind, account)
    report["negativeChecks"] = ["bad token", "unknown SKU", "429", "503", "refund without confirmation"]
    save()
    try:
        sales(check, full_refund=args.full_refund)
    except AssertionError as error:
        if matrix["invoice.refund"]["status"] != "failed":
            raise
        print(error)
        key = matrix["invoice.refund"]["fixtures"][-1]["id"]
        invoice = shop(f"invoices/{key}")
        placed = shop(f"orders/{invoice['order_id']}")
        matrix["invoice.refund"]["readBack"] = dict(status=placed["status"],
                                                   refunded=placed.get("total_refunded", 0))
        save()
    if "creditMemo.cancel" in matrix:
        cancellation = matrix["creditMemo.cancel"]
        try:
            cancel_memo(check, cancellation)
        except AssertionError as error:
            if cancellation["status"] != "failed":
                raise
            print(error)
        save()
    passed = sum(r["status"] == "passed" for r in matrix.values())
    print(f"{passed}/{len(matrix)} passed. See matrix for gaps.")
    if passed != len(matrix):
        raise SystemExit("Coverage incomplete")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks are active.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path, help="Commerce source checkout")
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--previous", type=Path, help="Reviewed previous bundle for the upgrade check")
    parser.add_argument("--release-sha256", help="Reviewed published digest; use tagged sources")
    parser.add_argument("--inventory-only", action="store_true")
    parser.add_argument("--full-refund", action="store_true",
                        help="Test a full invoice refund on a supporting shop instead of one of two units")
    run(parser.parse_args())
