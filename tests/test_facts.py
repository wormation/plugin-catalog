# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==13.0.0"]
# ///
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / ".agents/skills/verify-plugin/scripts"))
from facts import blockers  # noqa: E402

OLD = {"id": "demo", "version": "1.2.0", "hosts": ["api.example.com"]}


class FastLaneTest(unittest.TestCase):
    def reasons(self, old_tag="v1.2.0", new_tag="v1.2.1", sdk="1", **changes):
        return list(blockers(old_tag, new_tag, OLD, {**OLD, "version": "1.2.1", **changes}, {"1"}, {sdk}))

    def test_bugfix(self):
        self.assertEqual(self.reasons(), [])
        self.assertEqual(self.reasons("v1.2.9", "v1.2.10"), [])
        self.assertEqual(self.reasons(icons={"demo": "<svg/>"}), [])

    def test_full_test_needed(self):
        for arguments, message in (
            ({"new_tag": "v1.3.0"}, "patch release"), ({"new_tag": "v2.2.1"}, "patch release"),
            ({"old_tag": "v1.2.2"}, "patch release"), ({"new_tag": "v1.2.1-rc.1"}, "stable"),
            ({"hosts": ["other.example.com"]}, "hosts"), ({"future": True}, "future"), ({"sdk": "2"}, "SDK"),
        ):
            with self.subTest(arguments):
                reasons = self.reasons(**arguments)
                self.assertEqual(len(reasons), 1)
                self.assertIn(message, reasons[0])


if __name__ == "__main__":
    unittest.main()
