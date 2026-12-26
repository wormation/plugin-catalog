"""Verify an existing, pending B2B purchase order as its synthetic buyer."""
import bench


def verify(plugin, buyer, cart, address, *, digest, item_id, currency="EUR"):
    """IDs and expected currency come from independent shop reads, never node results."""
    if not __debug__:
        raise RuntimeError("Run without -O so the checks are active")
    if plugin["package"] != "adobe-commerce" or plugin["digest"] != digest:
        raise ValueError("Unexpected Commerce component")
    if not all(str(key).isdigit() and int(key) > 0 for key in (cart, address, item_id)):
        raise ValueError("Use positive entity IDs from the test fixture")
    kind = bench.node(plugin, "adobecommerce.purchaseordercart")
    assert kind.endswith(f"@{plugin['version']}:{digest}")
    config = dict(credential=buyer, resource="purchaseOrderCart", id=str(cart))

    def run(operation, **settings):
        status, rows, _ = bench.run(kind, dict(config, operation=operation, **settings))
        if status != "succeeded":
            raise RuntimeError(f"{operation}: {status}; inspect the private run")
        return rows

    def check_totals(data):
        assert data["quote_currency_code"] == currency
        assert data["subtotal"] == 19 and data["shipping_amount"] == 5 and data["grand_total"] == 24
        item, = data["items"]
        assert str(item["item_id"]) == str(item_id) and item["qty"] == 1 and item["row_total"] == 19

    totals, = run("purchaseOrderCart.totals")
    check_totals(totals)
    methods = run("purchaseOrderCart.shippingMethods", addressId=str(address))
    rate, = [r for r in methods if r["carrier_code"] == "flatrate" and r["method_code"] == "flatrate"]
    assert rate["available"] is True and rate["amount"] == totals["shipping_amount"]
    payment, = run("purchaseOrderCart.paymentInfo")
    check_totals(payment["totals"])
    assert "checkmo" in {m["code"] for m in payment["payment_methods"]}
    return {"version": plugin["version"], "component": digest,
            "purchaseOrderCart.totals": f"{currency} 19 + 5 = 24, matching quote item",
            "purchaseOrderCart.shippingMethods": "flatrate available for saved address, amount 5",
            "purchaseOrderCart.paymentInfo": "checkmo available, item and totals agree"}
