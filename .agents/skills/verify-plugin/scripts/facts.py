#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==13.0.0"]
# ///
"""Print what a published plugin release contains and requests. Installs nothing.

  uv run facts.py OWNER/REPOSITORY [--tag TAG]
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from catalog import MAX_BUNDLE, SUFFIX, TOPIC, Problem, github, need  # noqa: E402


def source(repository, tag, path):
    """A text file at the release tag, or nothing if it does not exist."""
    try:
        return github(f"repos/{repository}/contents/{path}?ref={quote(tag)}", "application/vnd.github.raw+json").decode()
    except Problem as error:
        if "404" in str(error):
            return ""
        raise


def facts(repository, tag=None):
    get = lambda path: json.loads(github(f"repos/{repository}{path}"))
    repo = get("")
    releases = [r for r in get("/releases?per_page=100") if not r["draft"]]
    stable = [r for r in releases if not r["prerelease"]]
    tag = tag or (get("/releases/latest")["tag_name"] if stable else None)
    release = next((r for r in releases if r["tag_name"] == tag), None)
    need(release, f"{repository}: no release {tag or ''}")
    assets = [a for a in release["assets"] if a["name"].endswith(SUFFIX)]
    need(len(assets) == 1, f"{repository} {tag}: expected one {SUFFIX} file, found {len(assets)}")
    bundle = github(f"repos/{repository}/releases/assets/{assets[0]['id']}", "application/octet-stream", MAX_BUNDLE)
    m = json.loads(bundle)["manifest"]
    commit = get(f"/commits/{quote(tag)}")["sha"]
    runs = get(f"/actions/runs?head_sha={commit}&per_page=20")["workflow_runs"]
    older = [r["tag_name"] for r in stable if r["published_at"] < release["published_at"]]
    readme = source(repository, tag, "README.md")
    sdk = {found for f in ("Cargo.toml", "package.json", "pyproject.toml")
           for found in re.findall(r".*plugin-sdk.*\d.*", source(repository, tag, f))}

    yield f"# {m['id']} {m['version']}"
    yield f"repository: {repo['full_name']} (id {repo['id']})"
    yield f"release: {release['html_url']} ({release['published_at'][:10]})"
    yield f"bundle SHA-256: {hashlib.sha256(bundle).hexdigest()}"
    yield f"previous release: {older[0] if older else 'none'}"
    if f"v{m['version']}" != tag:
        yield f"WARNING: tag {tag} and manifest version differ"
    if TOPIC not in repo["topics"]:
        yield f"WARNING: the repository has no {TOPIC} topic"
    for flag in ("private", "archived", "fork"):
        if repo[flag]:
            yield f"WARNING: the repository is {flag}"
    yield "\n## Requested access"
    yield f"nodes: {', '.join(m.get('kinds', [])) or 'none'}"
    yield f"hosts: {', '.join(m.get('hosts') or []) or 'none preset'}"
    for flag in ("tenant_hosts", "hosts_from_credentials", "http_credential", "credential_provider"):
        if m.get(flag):
            yield f"{flag}: yes"
    for t in m.get("credential_types", []):
        auth = t.get("auth") or {}
        yield f"credential {t['id']}: {t.get('label')} ({auth.get('kind')}; test {t.get('test_path') or 'none'})"
        for key in ("scope", "scopes"):
            if auth.get(key) or t.get(key):
                yield f"  {key}: {auth.get(key) or t.get(key)}"
    if m.get("requires_provider"):
        yield f"requires provider: {json.dumps(m['requires_provider'])}"
    known = {"requires_provider", "id", "version", "kinds", "hosts", "tenant_hosts", "hosts_from_credentials", "http_credential",
             "credential_provider", "credential_types", "credential_bindings", "execution", "icon", "icons", "protocol"}
    for kind, e in sorted((m.get("execution") or {}).items()):
        requires = e.get("requires", [])
        lookups = [r.removeprefix("choices:") for r in requires if r.startswith("choices:")]
        yield f"{kind}: {', '.join(r for r in requires if not r.startswith('choices:')) or 'none'}"
        if lookups:
            yield f"  lookups: {', '.join(lookups)}"
    if other := sorted(set(m) - known):
        yield f"also in the manifest, review by hand: {', '.join(other)}"
    yield "\n## Evidence to check"
    yield f"SDK: {'; '.join(sorted(s.strip() for s in sdk)) or 'not found'}"
    for run in runs:
        yield f"CI {run['name']}: {run['conclusion'] or run['status']} {run['html_url']}"
    if not runs:
        yield "CI: no run for the tagged commit"
    yield f"README names a maintainer: {'maybe, check it' if re.search('maintain', readme, re.I) else 'no'}"
    yield "README sections: " + (" | ".join(re.findall(r"^#{2,3} (.+)", readme, re.M)) or "none")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repository")
    parser.add_argument("--tag")
    args = parser.parse_args()
    try:
        # Escape control characters: the text comes from the plugin.
        for line in facts(args.repository, args.tag):
            print("".join(c if c == "\n" or c.isprintable() else "?" for c in line))
    except Problem as error:
        sys.exit(str(error))
