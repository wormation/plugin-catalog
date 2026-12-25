#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==13.0.0"]
# ///
"""Build and check the curated plugin catalog.

  uv run catalog.py build                      write v1/catalog.json
  uv run catalog.py check                      check all files without network access
  uv run catalog.py verify [PACKAGE ...]       compare entries with their GitHub releases
  uv run catalog.py image PACKAGE FILE --alt TEXT --release TAG [--caption TEXT]
"""

import argparse
import hashlib
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image

LEVELS = ["bronze", "silver", "gold", "platinum"]
CATEGORIES = {"commerce", "communication", "content", "development", "files", "productivity", "smart-home", "other"}
TOPIC = "wormation-plugin"
SUFFIX = ".wormation-plugin"
MAX_PLUGINS, MAX_SHOTS = 200, 6
MAX_CATALOG, MAX_IMAGE, MAX_THUMB = 1024 * 1024, 1024 * 1024, 80 * 1024
MAX_SITE, MAX_BUNDLE = 500 * 1024 * 1024, 64 * 1024 * 1024
MAX_SIZE, THUMB_WIDTH = (2560, 1600), 480
NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
SHA = re.compile(r"[0-9a-f]{64}")
VERSION = r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?"
FIELDS = {"package", "name", "summary", "category", "kind", "repository", "repositoryId", "tested"}
OPTIONAL = {"icon", "requires", "screenshots"}
SHOT = {"sha256", "thumbnailSha256", "width", "height", "alt", "release"}


class Problem(Exception):
    pass


def need(ok, message):
    if not ok:
        raise Problem(message)


def read(path):
    def unique(pairs):
        need(len({k for k, _ in pairs}) == len(pairs), f"{path}: duplicate key")
        return dict(pairs)

    try:
        return json.loads(path.read_text("utf-8"), object_pairs_hook=unique)
    except (OSError, ValueError) as error:
        raise Problem(f"{path}: {error}") from error


def text(value, limit):
    return isinstance(value, str) and value.strip() and len(value.encode()) <= limit and value.isprintable()


def level_of(rules, results):
    """The highest level with no open rule in it or below it."""
    reached = None
    for level in LEVELS:
        if any(results[r["id"]]["status"] == "todo" for r in rules if r["level"] == level):
            break
        reached = level
    return reached


def check_quality(package, rules, results):
    need(isinstance(results, dict) and set(results) == {r["id"] for r in rules},
         f"quality/{package}.json: list every rule exactly once")
    for rule in rules:
        where, result = f"quality/{package}.json: {rule['id']}", results[rule["id"]]
        status = result.get("status")
        need(status in {"done", "todo", "exempt"}, f"{where}: unknown status")
        if status == "done":
            need(set(result) == {"status", "evidence"} and str(result["evidence"]).startswith("https://"),
                 f"{where}: done needs a link to evidence")
        else:
            need(set(result) == {"status", "reason"} and text(result["reason"], 300), f"{where}: {status} needs a reason")
            need(status != "exempt" or rule["level"] != "bronze", f"{where}: Bronze rules cannot be exempt")


def check_image(root, package, digest, limit, size=None):
    path = root / "images" / package / f"{digest}.webp"
    need(path.is_file(), f"{path}: missing")
    data = path.read_bytes()
    need(len(data) <= limit, f"{path}: too large")
    need(hashlib.sha256(data).hexdigest() == digest, f"{path}: digest does not match its name")
    with Image.open(io.BytesIO(data)) as image:
        need(image.format == "WEBP" and not getattr(image, "is_animated", False), f"{path}: must be a still WebP image")
        need(not image.info.keys() & {"exif", "xmp", "icc_profile"}, f"{path}: contains metadata")
        need(image.width <= MAX_SIZE[0] and image.height <= MAX_SIZE[1], f"{path}: too many pixels")
        need(size is None or image.size == size, f"{path}: width or height differs from the entry")
        need(size is not None or image.width <= THUMB_WIDTH, f"{path}: thumbnail is too wide")
        image.load()


def check_entry(root, name, e):
    where = f"plugins/{name}.json"
    need(isinstance(e, dict) and "level" not in e, f"{where}: the level is calculated, remove it")
    need(FIELDS <= set(e) <= FIELDS | OPTIONAL, f"{where}: missing or unknown fields")
    need(e["package"] == name and NAME.fullmatch(name), f"{where}: file name and package differ")
    need(text(e["name"], 80) and text(e["summary"], 300), f"{where}: invalid name or summary")
    need(e["category"] in CATEGORIES, f"{where}: unknown category")
    need(e["kind"] in {"plugin", "credential-provider"}, f"{where}: unknown kind")
    need(re.fullmatch(r"[a-z0-9:-]{0,64}", e.get("icon", "")), f"{where}: invalid icon")
    need(re.fullmatch(r"[A-Za-z0-9-]{1,39}/[A-Za-z0-9._-]{1,100}", e["repository"]), f"{where}: invalid repository")
    need(type(e["repositoryId"]) is int and e["repositoryId"] > 0, f"{where}: invalid repositoryId")
    tested = e["tested"]
    need(set(tested) == {"tag", "bundleSha256", "wormation", "date"}, f"{where}: incomplete test record")
    need(re.fullmatch("v" + VERSION, tested["tag"]), f"{where}: tag must look like v1.2.0")
    need(SHA.fullmatch(tested["bundleSha256"]), f"{where}: invalid bundleSha256")
    need(re.fullmatch(VERSION, tested["wormation"]), f"{where}: invalid Wormation version")
    try:
        need(date.fromisoformat(tested["date"]) <= date.today(), f"{where}: the test date is in the future")
    except ValueError as error:
        raise Problem(f"{where}: invalid test date") from error
    shots = e.get("screenshots", [])
    need(len(shots) <= MAX_SHOTS, f"{where}: at most {MAX_SHOTS} screenshots")
    for shot in shots:
        need(SHOT <= set(shot) <= SHOT | {"caption"}, f"{where}: incomplete screenshot")
        need(text(shot["alt"], 300), f"{where}: a screenshot needs alternative text")
        need("caption" not in shot or text(shot["caption"], 200), f"{where}: invalid caption")
        need(re.fullmatch("v" + VERSION, shot["release"]), f"{where}: invalid screenshot release")
        need(SHA.fullmatch(shot["sha256"]) and SHA.fullmatch(shot["thumbnailSha256"]), f"{where}: invalid image digest")
        check_image(root, name, shot["sha256"], MAX_IMAGE, (shot["width"], shot["height"]))
        check_image(root, name, shot["thumbnailSha256"], MAX_THUMB)


def build(root):
    """Validate all sources and return the published catalog."""
    rules = read(root / "rules.json")
    need(len({r["id"] for r in rules}) == len(rules) and {r["level"] for r in rules} <= set(LEVELS), "rules.json: invalid rules")
    entries = {p.stem: read(p) for p in sorted((root / "plugins").glob("*.json"))}
    records = {p.stem for p in (root / "quality").glob("*.json")}
    need(records == set(entries), f"plugins/ and quality/ differ: {sorted(records ^ set(entries))}")
    need(len(entries) <= MAX_PLUGINS, "too many plugins")
    plugins = []
    for name, entry in entries.items():
        check_entry(root, name, entry)
        requires = entry.get("requires", [])
        need(len(requires) <= 4 and all(r != name and entries.get(r, {}).get("kind") == "credential-provider" for r in requires),
             f"plugins/{name}.json: requires must name credential providers in this catalog")
        results = read(root / "quality" / f"{name}.json")
        check_quality(name, rules, results)
        shots = entry.get("screenshots", [])
        need(results["screenshots"]["status"] != "done" or len(shots) >= 2,
             f"quality/{name}.json: screenshots needs at least two images")
        level = level_of(rules, results)
        need(level, f"quality/{name}.json: below Bronze, do not list it")
        checks = [{"rule": r["id"], "status": results[r["id"]]["status"],
                   **({"note": results[r["id"]]["reason"]} if "reason" in results[r["id"]] else {})} for r in rules]
        plugins.append({**entry, "level": level, "checks": checks})
    ids = [p["repositoryId"] for p in plugins]
    need(len(set(ids)) == len(ids), "two entries use the same repository")
    data = json.dumps({"schema": 1, "rules": rules, "plugins": plugins}, ensure_ascii=False, indent=2) + "\n"
    need(len(data.encode()) <= MAX_CATALOG, "the catalog is larger than 1 MiB")
    return data


def check(root):
    path = root / "v1" / "catalog.json"
    need(path.is_file() and path.read_text("utf-8") == build(root), "v1/catalog.json is outdated. Run: uv run catalog.py build")
    size = 0
    for file in (root / "images").rglob("*"):
        if file.is_file():
            need(file.suffix == ".webp" and SHA.fullmatch(file.stem), f"{file}: unexpected file")
            size += file.stat().st_size
    need(size <= MAX_SITE, "the published site is larger than 500 MB")


class NoToken(urllib.request.HTTPRedirectHandler):
    """Release downloads redirect to storage, which must not get the token."""

    def redirect_request(self, *args):
        request = super().redirect_request(*args)
        if request:
            request.remove_header("Authorization")
        return request


def github(path, accept="application/vnd.github+json", limit=4 * 1024 * 1024):
    headers = {"Accept": accept, "User-Agent": "plugin-catalog"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/{path}", headers=headers)
    try:
        with urllib.request.build_opener(NoToken).open(request, timeout=30) as response:
            data = response.read(limit + 1)
    except (urllib.error.URLError, TimeoutError) as error:
        raise Problem(f"GitHub {path}: {error}") from error
    need(len(data) <= limit, f"GitHub {path}: response too large")
    return data


def verify(entry, get=github):
    name, repository, tested = entry["package"], entry["repository"], entry["tested"]
    repo = json.loads(get(f"repos/{repository}"))
    need(repo["id"] == entry["repositoryId"], f"{name}: repositoryId is {repo['id']}")
    need(repo["full_name"].lower() == repository.lower(), f"{name}: the repository is now {repo['full_name']}")
    need(not (repo["private"] or repo["archived"] or repo["fork"]), f"{name}: repository is private, archived or a fork")
    need(TOPIC in repo["topics"], f"{name}: repository has no {TOPIC} topic")
    release = json.loads(get(f"repos/{repository}/releases/tags/{tested['tag']}"))
    need(not release["draft"], f"{name}: the release is a draft")
    assets = [a for a in release["assets"] if a["name"].endswith(SUFFIX)]
    need(len(assets) == 1, f"{name}: expected one {SUFFIX} file")
    bundle = get(f"repos/{repository}/releases/assets/{assets[0]['id']}", "application/octet-stream", MAX_BUNDLE)
    digest = hashlib.sha256(bundle).hexdigest()
    need(digest == tested["bundleSha256"], f"{name}: the release file has SHA-256 {digest}")
    manifest = json.loads(bundle)["manifest"]
    need(f"v{manifest['version']}" == tested["tag"] and manifest["id"] == name,
         f"{name}: the manifest names another package or version")
    provider = manifest.get("credential_provider") is True
    need(provider == (entry["kind"] == "credential-provider"), f"{name}: the kind differs from the manifest")


def add_image(root, package, source, alt, release, caption=None):
    path = root / "plugins" / f"{package}.json"
    entry = read(path)
    folder = root / "images" / package
    with Image.open(source) as original:
        need(original.format in {"PNG", "WEBP"} and not getattr(original, "is_animated", False), "Use a still PNG or WebP image")
        # A new image carries only pixels, no metadata.
        image = Image.new("RGB", original.size, "white")
        pixels = original.convert("RGBA")
        image.paste(pixels, mask=pixels.getchannel("A"))
    image.thumbnail(MAX_SIZE)
    small = image.copy()
    small.thumbnail((THUMB_WIDTH, THUMB_WIDTH * 4))

    def encode(picture, limit):
        for quality in range(90, 30, -10):
            buffer = io.BytesIO()
            picture.save(buffer, "WEBP", quality=quality, method=6)
            if buffer.tell() <= limit:
                data = buffer.getvalue()
                digest = hashlib.sha256(data).hexdigest()
                folder.mkdir(parents=True, exist_ok=True)
                (folder / f"{digest}.webp").write_bytes(data)
                return digest
        raise Problem("The image stays too large. Crop it first")

    shot = {"sha256": encode(image, MAX_IMAGE), "thumbnailSha256": encode(small, MAX_THUMB),
            "width": image.width, "height": image.height, "alt": alt, **({"caption": caption} if caption else {}), "release": release}
    entry.setdefault("screenshots", []).append(shot)
    need(len(entry["screenshots"]) <= MAX_SHOTS, f"at most {MAX_SHOTS} screenshots")
    path.write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", "utf-8")
    return shot


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build")
    commands.add_parser("check")
    commands.add_parser("verify").add_argument("packages", nargs="*")
    image = commands.add_parser("image")
    image.add_argument("package")
    image.add_argument("file", type=Path)
    image.add_argument("--alt", required=True)
    image.add_argument("--release", required=True)
    image.add_argument("--caption")
    args = parser.parse_args()
    failed = False
    try:
        if args.command == "build":
            (root / "v1").mkdir(exist_ok=True)
            (root / "v1" / "catalog.json").write_text(build(root), "utf-8")
        elif args.command == "check":
            check(root)
        elif args.command == "image":
            add_image(root, args.package, args.file, args.alt, args.release, args.caption)
        else:
            for path in sorted((root / "plugins").glob("*.json")):
                if args.packages and path.stem not in args.packages:
                    continue
                try:
                    verify(read(path))
                    print(f"{path.stem}: release matches")
                except (Problem, KeyError, ValueError) as error:
                    failed = True
                    print(f"error: {path.stem}: {error}", file=sys.stderr)
    except Problem as error:
        failed = True
        print(f"error: {error}", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
