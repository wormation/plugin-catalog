# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==13.0.0"]
# ///
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME))
import catalog  # noqa: E402

RULES = json.loads((HOME / "rules.json").read_text())
BUNDLE = json.dumps({"manifest": {"id": "demo", "version": "1.2.0"}}).encode()


class CatalogTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ("plugins", "quality", "images", "v1"):
            (self.root / name).mkdir()
        (self.root / "rules.json").write_text(json.dumps(RULES))
        self.entry = {
            "package": "demo", "name": "Demo", "summary": "Create records", "category": "other", "kind": "plugin",
            "repository": "org/demo", "repositoryId": 12,
            "tested": {"tag": "v1.2.0", "bundleSha256": hashlib.sha256(BUNDLE).hexdigest(), "wormation": "0.65.0", "date": "2026-12-25"},
        }
        self.quality = {r["id"]: {"status": "done", "evidence": "https://example.com/1"} for r in RULES}
        self.quality["screenshots"] = {"status": "exempt", "reason": "Fixture"}

    def save(self, name="demo", entry=None):
        (self.root / "plugins" / f"{name}.json").write_text(json.dumps(entry or self.entry))
        (self.root / "quality" / f"{name}.json").write_text(json.dumps(self.quality))

    def built(self):
        self.save()
        return json.loads(catalog.build(self.root))["plugins"][0]

    def rejects(self, message):
        self.save()
        with self.assertRaisesRegex(catalog.Problem, message):
            catalog.build(self.root)

    def image(self, size=(1600, 1000), **options):
        path = self.root / "source.png"
        Image.effect_noise(size, 40).save(path, **options)
        self.save()
        catalog.add_image(self.root, "demo", path, "Demo node", "v1.2.0")
        self.entry = json.loads((self.root / "plugins" / "demo.json").read_text())
        return self.entry["screenshots"][-1]

    def todo(self, rule):
        self.quality[rule] = {"status": "todo", "reason": "Still open"}

    def test_level_is_the_highest_without_an_open_rule(self):
        self.assertEqual(self.built()["level"], "platinum")
        self.todo("all-operations")
        self.assertEqual(self.built()["level"], "gold")
        self.todo("paging")
        self.assertEqual(self.built()["level"], "bronze", "a lower open rule outweighs higher ones")
        self.quality["paging"] = {"status": "exempt", "reason": "The service returns single records"}
        plugin = self.built()
        self.assertEqual(plugin["level"], "gold")
        self.assertIn({"rule": "paging", "status": "exempt", "note": "The service returns single records"}, plugin["checks"])

    def test_rule_results(self):
        self.todo("least-access")
        self.rejects("below Bronze")
        self.quality["least-access"] = {"status": "exempt", "reason": "No"}
        self.rejects("cannot be exempt")
        self.quality["least-access"] = {"status": "done"}
        self.rejects("link to evidence")
        del self.quality["least-access"]
        self.rejects("every rule")

    def test_entries(self):
        for change, message in (
            ({"level": "gold"}, "calculated"), ({"tested": {"tag": "v1.2.0"}}, "test record"), ({"category": "x"}, "category"),
            ({"repositoryId": True}, "repositoryId"), ({"requires": ["missing"]}, "credential providers"), ({"extra": 1}, "unknown fields"),
            ({"tested": {**self.entry["tested"], "date": "2999-01-01"}}, "future"), ({"package": "other"}, "differ"),
        ):
            with self.subTest(message):
                original = self.entry
                self.entry = {**original, **change}
                self.rejects(message)
                self.entry = original

    def test_repository_is_unique(self):
        self.save("other", {**self.entry, "package": "other"})
        self.rejects("same repository")

    def test_outdated_or_edited_catalog(self):
        self.save()
        path = self.root / "v1" / "catalog.json"
        path.write_text(catalog.build(self.root))
        catalog.check(self.root)
        path.write_text(path.read_text().replace("platinum", "gold", 1))
        with self.assertRaisesRegex(catalog.Problem, "outdated"):
            catalog.check(self.root)

    def test_images(self):
        info = Image.Exif()
        info[0x010E] = "private note"
        shot = self.image((3000, 1500), exif=info)
        self.assertEqual((shot["width"], shot["height"]), (2560, 1280))
        path = self.root / "images" / "demo" / f"{shot['sha256']}.webp"
        self.assertNotIn(b"private note", path.read_bytes())
        self.built()
        self.quality["screenshots"] = {"status": "done", "evidence": "https://example.com/1"}
        self.rejects("two images")
        self.image()
        self.built()
        self.entry["screenshots"][0]["alt"] = " "
        self.rejects("alternative text")
        self.entry["screenshots"][0]["alt"] = "Demo node"
        self.entry["screenshots"] *= 4
        self.rejects("at most 6")
        self.entry["screenshots"] = self.entry["screenshots"][:2]
        path.write_bytes(b"changed")
        self.rejects("digest")

    def test_image_formats(self):
        def store(name, **options):
            path = self.root / name
            frames = [Image.new("RGB", (40, 40), color) for color in ("red", "blue")]
            frames[0].save(path, **options, **({"append_images": frames[1:]} if options.get("save_all") else {}))
            data = path.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            (self.root / "images" / "demo").mkdir(exist_ok=True)
            (self.root / "images" / "demo" / f"{digest}.webp").write_bytes(data)
            return digest

        for name, options in (("a.png", {}), ("a.webp", {"save_all": True, "duration": 50})):
            with self.subTest(name), self.assertRaisesRegex(catalog.Problem, "still WebP"):
                catalog.check_image(self.root, "demo", store(name, **options), catalog.MAX_IMAGE, (40, 40))
        with self.assertRaisesRegex(catalog.Problem, "too large"):
            catalog.check_image(self.root, "demo", store("b.webp"), 10, (40, 40))
        svg = self.root / "a.svg"
        svg.write_text("<svg/>")
        self.save()
        with self.assertRaises(OSError):
            catalog.add_image(self.root, "demo", svg, "Demo", "v1.2.0")

    def test_release(self):
        repo = {"id": 12, "full_name": "org/demo", "private": False, "archived": False, "fork": False, "topics": [catalog.TOPIC]}
        release = {"draft": False, "assets": [{"id": 7, "name": "demo-1.2.0.wormation-plugin"}]}

        def verify(bundle=BUNDLE, entry=None, **changes):
            def get(path, *_):
                if path.endswith("/assets/7"):
                    return bundle
                return json.dumps(release if "/releases/tags/v1.2.0" in path else {**repo, **changes}).encode()

            catalog.verify({**self.entry, **(entry or {})}, get)

        verify()
        for arguments, message in (
            ({"id": 13}, "repositoryId"), ({"full_name": "new/demo"}, "now new/demo"), ({"archived": True}, "archived"),
            ({"topics": []}, "topic"), ({"bundle": b"other"}, "SHA-256"), ({"entry": {"package": "x"}}, "another package"),
            ({"entry": {"kind": "credential-provider"}}, "kind"),
        ):
            with self.subTest(message), self.assertRaisesRegex(catalog.Problem, message):
                verify(**arguments)


if __name__ == "__main__":
    unittest.main()
