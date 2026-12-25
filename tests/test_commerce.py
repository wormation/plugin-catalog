"""Operation coverage must agree with both the source and the installed form."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
from commerce.check import inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.operations = [{"value": f"op.{i}", "parents": [f"r{i % 24}"]} for i in range(159)]
        self.resources = [{"value": f"r{i}"} for i in range(24)]
        self.schema = {"fields": [
            {"name": "resource", "options": self.resources},
            {"name": "operation", "options": self.operations},
        ]}
        self.source = "pub const OPERATIONS: &[Operation] = &[\n" + "".join(
            f'op!(\n  "op.{i}", "Example", NONE),\n' for i in range(159)
        ) + "];"

    def test_exact_inventory(self):
        result = inventory(self.source, self.schema)
        self.assertEqual(len(result), 159)
        self.assertEqual(result["op.158"], "r14")

    def test_duplicate_source_or_selector(self):
        with self.assertRaises(ValueError):
            inventory(self.source.replace('"op.1"', '"op.0"'), self.schema)
        self.operations.append(self.operations[0])
        with self.assertRaises(ValueError):
            inventory(self.source, self.schema)

    def test_duplicate_resource(self):
        self.resources.append(self.resources[0])
        with self.assertRaises(ValueError):
            inventory(self.source, self.schema)

    def test_unknown_resource_or_operation(self):
        self.operations[0]["parents"] = ["other"]
        with self.assertRaises(ValueError):
            inventory(self.source, self.schema)
        self.operations[0] = {"value": "unexpected", "parents": ["r0"]}
        with self.assertRaises(ValueError):
            inventory(self.source, self.schema)

    def test_dropped_operation_in_both_sources(self):
        self.operations.pop()
        with self.assertRaises(ValueError):
            inventory(self.source.replace('op!(\n  "op.158", "Example", NONE),\n', ''), self.schema)


if __name__ == "__main__":
    unittest.main()
