"""Operation coverage must agree with both the source and the installed form."""
import base64
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
from commerce.check import cancel_memo, check_v4_upgrade, inventory, invoice_refund, label, order
from commerce.purchase_order import verify as verify_purchase_order
from commerce.saas import Sandbox


class PaymentMethodTests(unittest.TestCase):
    def test_guest_payments_are_local_and_opt_in(self):
        with patch("commerce.check.shop", return_value="cart") as shop:
            with self.assertRaises(ValueError):
                order(payment="external")
            shop.assert_not_called()
            order()
            self.assertEqual(shop.call_args.args[1]["paymentMethod"], {"method": "checkmo"})
            order(payment="wormation_test")
            self.assertEqual(shop.call_args.args[1]["paymentMethod"], {"method": "wormation_test"})


class PurchaseOrderTests(unittest.TestCase):
    def setUp(self):
        self.plugin = dict(package="adobe-commerce", version="3.1.0", digest="pin",
                           kinds=["tenantpkg.adobe-commerce.adobecommerce.purchaseordercart@3.1.0:pin"])
        self.totals = dict(quote_currency_code="EUR", subtotal=19, shipping_amount=5, grand_total=24,
                           items=[dict(item_id=17, qty=1, row_total=19)])
        self.rate = dict(carrier_code="flatrate", method_code="flatrate", amount=5, available=True)
        self.payment = dict(totals=self.totals.copy(), payment_methods=[dict(code="checkmo")])

    def check(self, **overrides):
        inputs = dict(digest="pin", item_id=17)
        inputs.update(overrides)
        results = [("succeeded", [row], "") for row in (self.totals, self.rate, self.payment)]
        with patch("bench.run", side_effect=results) as run:
            verify_purchase_order(self.plugin, "buyer", 42, 9, **inputs)
            settings = [call.args[1] for call in run.call_args_list]
            self.assertEqual([s["operation"] for s in settings], [
                "purchaseOrderCart.totals", "purchaseOrderCart.shippingMethods", "purchaseOrderCart.paymentInfo"])
            self.assertEqual([s.get("addressId") for s in settings], [None, "9", None])
            self.assertTrue(all(s["id"] == "42" and s["credential"] == "buyer" for s in settings))

    def test_pinned_buyer_operations(self):
        self.check()
        with self.assertRaises(ValueError):
            self.check(digest="different")

    def test_rejects_mismatched_results(self):
        with self.assertRaises(AssertionError):
            self.check(item_id=18)
        with patch.dict(self.rate, available=False), self.assertRaises(AssertionError):
            self.check()
        with patch.dict(self.payment["totals"], grand_total=19), self.assertRaises(AssertionError):
            self.check()
        with patch.dict(self.payment, payment_methods=[]), self.assertRaises(AssertionError):
            self.check()


class SandboxTests(unittest.TestCase):
    def setUp(self):
        prefix = "devlink.adobe-commerce.adobecommerce."
        self.credential = dict(id="account", type="plugin:devlink.adobe-commerce.saas:test",
                               publicMeta={"origin": "https://na1-sandbox.api.commerce.adobe.com"})
        self.flow = dict(id="flow", nodes=[
            dict(id="start", type="trigger.start"),
            dict(id="other", type="core.log"),
            dict(id="read", type=prefix + "product", configJson='{"credential":"account"}'),
        ])
        self.link = dict(package="adobe-commerce", compileStatus="ready", digest="digest")

    def test_requires_matching_sandbox_account_and_digest(self):
        for origin in ("http://na1-sandbox.api.commerce.adobe.com", "https://na1.api.commerce.adobe.com",
                       "https://na1-sandbox.api.commerce.adobe.com.example.test"):
            with self.assertRaises(ValueError):
                Sandbox(self.flow, dict(self.credential, publicMeta={"origin": origin}), "digest")
        with self.assertRaises(AssertionError):
            Sandbox(self.flow, dict(self.credential, id="different"), "digest")
        with patch("bench.call", return_value={"links": [self.link]}), self.assertRaises(AssertionError):
            Sandbox(self.flow, self.credential, "different")

    def test_unsaved_isolated_draft_and_redacted_errors(self):
        with patch("bench.call", return_value={"links": [self.link]}):
            app = Sandbox(self.flow, self.credential, "digest")
        with patch("bench.execute", return_value=("failed", [], "Magento API error 404: private")) as execute:
            with self.assertRaisesRegex(RuntimeError, "^product.list: failed, HTTP 404$"):
                app.run("product.list")
            draft = execute.call_args.args[0]
            self.assertEqual([n["id"] for n in draft["nodes"]], ["start", "step"])
            self.assertEqual(draft["edges"], [{"from": "start", "to": "step"}])
            self.assertEqual(len(self.flow["nodes"]), 3)

    def test_cleanup_rejects_mismatched_or_ambiguous_search(self):
        with patch("bench.call", return_value={"links": [self.link]}):
            app = Sandbox(self.flow, self.credential, "digest")
        for count in (1, 2):
            page = {"total_count": count, "items": [{"sku": "OTHER"}]}
            with patch.object(app, "run", return_value=[page]), self.assertRaises(AssertionError):
                app.find("product", "sku", "TEST")


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.removed = ["website.update", "website.delete", "storeGroup.update", "storeGroup.delete",
                        "storeView.update", "storeView.delete", "invoice.void", "creditMemo.cancel"]
        ids = [f"op.{i}" for i in range(151)] + self.removed
        self.operations = [{"value": op, "parents": [f"r{i % 24}"]} for i, op in enumerate(ids)]
        self.resources = [{"value": f"r{i}"} for i in range(24)]
        self.schema = {"fields": [
            {"name": "resource", "options": self.resources},
            {"name": "operation", "options": self.operations},
        ]}
        self.source = "pub const OPERATIONS: &[Operation] = &[\n" + "".join(
            f'op!(\n  "{op}", "Example", NONE),\n' for op in ids
        ) + "];"

    def test_exact_inventory(self):
        result = inventory(self.source, self.schema, major=3)
        self.assertEqual(len(result), 159)
        self.assertEqual(result["creditMemo.cancel"], "r14")

    def test_v4_preserves_each_retained_id_and_resource(self):
        previous = inventory(self.source, self.schema, major=3)
        retained = {op: r for op, r in previous.items() if op not in self.removed}
        check_v4_upgrade(self.schema, retained)
        with self.assertRaises(ValueError):
            check_v4_upgrade(self.schema, dict(retained, **{"op.0": "r1"}))
        retained["replacement"] = retained.pop("op.0")
        with self.assertRaises(ValueError):
            check_v4_upgrade(self.schema, retained)

    def test_v4_excludes_unsupported_writes(self):
        with self.assertRaises(ValueError):
            inventory(self.source, self.schema, major=4)
        del self.operations[151:]
        source = self.source
        for op in self.removed:
            source = source.replace(f'op!(\n  "{op}", "Example", NONE),\n', '')
        self.assertEqual(len(inventory(source, self.schema, major=4)), 151)
        for op in self.removed:
            with self.subTest(op=op), patch.dict(self.operations[0], value=op), self.assertRaises(ValueError):
                inventory(source.replace('"op.0"', f'"{op}"'), self.schema, major=4)

    def test_duplicate_source_or_selector(self):
        with self.assertRaises(ValueError):
            inventory(self.source.replace('"op.1"', '"op.0"'), self.schema, major=3)
        self.operations.append(self.operations[0])
        with self.assertRaises(ValueError):
            inventory(self.source, self.schema, major=3)

    def test_duplicate_resource(self):
        self.resources.append(self.resources[0])
        with self.assertRaises(ValueError):
            inventory(self.source, self.schema, major=3)

    def test_unknown_resource_or_operation(self):
        self.operations[0]["parents"] = ["other"]
        with self.assertRaises(ValueError):
            inventory(self.source, self.schema, major=3)
        self.operations[0] = {"value": "unexpected", "parents": ["r0"]}
        with self.assertRaises(ValueError):
            inventory(self.source, self.schema, major=3)

    def test_dropped_operation_in_both_sources(self):
        self.operations.pop()
        with self.assertRaises(ValueError):
            inventory(self.source.replace('op!(\n  "creditMemo.cancel", "Example", NONE),\n', ''), self.schema, major=3)


class SalesTests(unittest.TestCase):
    def cancel(self, record, *, before=1, after=3, refunded=0, rejected=False):
        def snapshot(state, amount):
            return [dict(entity_id=9, invoice_id=7, order_id=5, state=state, grand_total=24),
                    dict(grand_total=24, total_refunded=amount),
                    dict(entity_id=7, order_id=5, grand_total=24, base_total_refunded=amount)]

        def check(operation, expected, verify, **settings):
            self.assertEqual(operation, "creditMemo.cancel")
            self.assertEqual(settings, dict(id="9", confirm=True))
            if rejected:
                raise AssertionError("Rejected by shop")
            self.assertTrue(verify([dict(creditMemoId=9, result=True)]))

        responses = [7, *snapshot(before, 0), *snapshot(after, refunded)]
        with patch("commerce.check.order", return_value=5), patch("bench.compose", return_value="9"), \
                patch("commerce.check.shop", side_effect=responses):
            cancel_memo(check, record)

    def test_cancellation_requires_persisted_transition_without_refund(self):
        self.cancel({})
        for invalid in [dict(before=2), dict(after=1), dict(refunded=24)]:
            with self.subTest(**invalid), self.assertRaises(AssertionError):
                self.cancel({}, **invalid)

    def test_cancellation_reads_back_rejected_attempt(self):
        record = {}
        with self.assertRaisesRegex(AssertionError, "Rejected by shop"):
            self.cancel(record, after=1, rejected=True)
        self.assertEqual(record["before"], record["readBack"])
        self.assertEqual(record["readBack"]["state"], 1)

    def refund(self, *, full=False, wrong_invoice=False, wrong_total=False):
        qty = 1 if full else 2
        total = 24 if full else 19
        order = dict(items=[dict(item_id=42, qty_invoiced=qty, price=19, qty_refunded=1)],
                     total_paid=24 * qty, grand_total=24 * qty, total_refunded=total, total_offline_refunded=total)
        responses = {
            "orders/2": order,
            "creditmemo/4": dict(invoice_id=9 if wrong_invoice else 3, order_id=2,
                                 items=[dict(order_item_id=42, qty=1)], grand_total=total),
            "invoices/3": dict(base_total_refunded=0 if wrong_total else total),
        }
        capture = dict(transaction_id=5)
        calls = []

        def check(op, expected, verify, **config):
            calls.append(op)
            if op == "transaction.get":
                self.assertEqual(config, {"id": "5"})
                self.assertTrue(verify([capture]))
                self.assertFalse(verify([dict(transaction_id=6)]))
                return
            self.assertEqual(config["id"], "3")
            self.assertIs(config["online"], False)
            self.assertIs(config["confirm"], True)
            if full:
                self.assertNotIn("items", config)
                self.assertNotIn("arguments", config)
            else:
                self.assertEqual(json.loads(config["items"]), [dict(order_item_id=42, qty=1)])
                self.assertEqual(json.loads(config["arguments"]), {"shipping_amount": 0})
            self.assertEqual(verify([dict(invoiceId=3, creditMemoId="4")]), not (wrong_invoice or wrong_total))

        with patch("commerce.check.order", return_value=2) as place, \
             patch("commerce.check.paid_invoice", return_value=(3, capture)), \
             patch("commerce.check.shop", side_effect=responses.__getitem__):
            invoice_refund(check, full=full)
        place.assert_called_once_with(qty=qty)
        self.assertEqual(calls, ["transaction.get", "invoice.refund"])

    def test_partial_and_full_refunds(self):
        self.refund()
        self.refund(full=True)

    def test_mismatched_memo_or_invoice_cannot_pass(self):
        self.refund(wrong_invoice=True)
        self.refund(wrong_total=True)

    def test_label_must_match_shipment_and_bytes(self):
        shipment = dict(increment_id="000001", order_id=5)

        def shop(path, body=None):
            if path == "shipment/":
                shipment["shipping_label"] = base64.b64encode(body["entity"]["shipping_label"].encode()).decode()
            return shipment

        def check(op, expected, verify, **config):
            self.assertEqual((op, config), ("shipment.label", {"id": "3"}))
            self.assertTrue(verify([dict(shipmentId=3, label=shipment["shipping_label"])]))
            self.assertFalse(verify([dict(shipmentId=4, label=shipment["shipping_label"])]))
            self.assertFalse(verify([dict(shipmentId=3, label="")]))

        with patch("commerce.check.shop", side_effect=shop):
            label(check, 3)


if __name__ == "__main__":
    unittest.main()
