"""Use scoped n8n API keys on the disposable bench without writing them to disk."""

from contextlib import contextmanager
from email import message_from_bytes
import json
import secrets
import subprocess
import time

import bench

OWNER = "ada@example.org"


def owner_login():
    # n8n requires a digit even if the random hex suffix contains only letters.
    return {"emailOrLdapLoginId": OWNER, "password": bench.env()["SERVICE_PASSWORD"] + "1"}


def request(path, *, body=None, method=None, headers=None):
    """Reach the local proxy with the same hostname and CA the worker uses."""
    # Send both the authentication headers and JSON on stdin, outside the process list.
    options = [f'header = {json.dumps(f"{k}: {v}")}' for k, v in (headers or {}).items()]
    if body is not None:
        options.append("data = " + json.dumps(json.dumps(body)))
    output = subprocess.check_output([
        "curl", "-q", "-siS", "--noproxy", "*", "--cacert", bench.STATE / "tls/ca.crt",
        "--resolve", "n8n.bench.test:18443:127.0.0.1", "--max-time", "30",
        "-X", method or ("POST" if body is not None else "GET"),
        "-H", "Content-Type: application/json", "--config", "-", "https://n8n.bench.test:18443" + path,
    ], input="\n".join(options).encode())
    head, reply = output.split(b"\r\n\r\n", 1)
    status, fields = head.split(b"\r\n", 1)
    return int(status.split()[1]), message_from_bytes(fields), reply


@contextmanager
def api_key(*scopes):
    """Keep the context open while using the connection. Revoke the key on exit."""
    status, headers, _ = request("/rest/login", body=owner_login())
    if status != 200:
        raise RuntimeError(f"n8n login: HTTP {status}")
    session = {"Cookie": headers["Set-Cookie"].split(";", 1)[0]}
    status, _, reply = request("/rest/api-keys", headers=session, body={
        "label": "Wormation bench " + secrets.token_hex(4),
        "scopes": list(scopes), "expiresAt": int(time.time()) + 86400,
    })
    if status not in (200, 201):
        raise RuntimeError(f"n8n key creation: HTTP {status}")
    key = json.loads(reply)["data"]
    try:
        yield key["rawApiKey"]
    finally:
        status, _, _ = request("/rest/api-keys/" + key["id"], method="DELETE", headers=session)
        if status != 200:
            raise RuntimeError(f"n8n key revocation: HTTP {status}")


if __name__ == "__main__":
    status, _, _ = request("/rest/owner/setup", body={
        "email": OWNER, "firstName": "Ada", "lastName": "River", "password": owner_login()["password"],
    })
    if status != 200:
        raise RuntimeError(f"n8n owner setup: HTTP {status}")
    with api_key("workflow:create") as key:
        for name in ("Import café orders", "Check roast dates", "Send dispatch notes",
                     "Review low stock", "Publish weekly sales"):
            status, _, _ = request("/api/v1/workflows", headers={"X-N8N-API-KEY": key},
                                   body={"name": name, "nodes": [], "connections": {}, "settings": {}})
            if status not in (200, 201):
                raise RuntimeError(f"n8n workflow creation: HTTP {status}")
