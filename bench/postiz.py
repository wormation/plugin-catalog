"""Connect the disposable Postiz installation to the local Mastodon instance."""
import json
import os
import secrets
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlencode, urlsplit

import bench

STATE = bench.STATE
POSTIZ = "https://postiz.bench.test"
MASTODON = "https://mastodon.bench.test"
CALLBACK = POSTIZ + "/integrations/social/mastodon"


def request(url, data=None, *, key=None, form=False, redirect=False):
    dest = urlsplit(url)
    if dest.scheme != "https" or dest.netloc not in ("postiz.bench.test", "mastodon.bench.test"):
        raise ValueError("Unexpected service")
    jar = STATE / (dest.hostname + ".cookies")
    args = ["curl", "-sS", "--cacert", STATE / "tls/ca.crt", "--connect-to",
            f"{dest.hostname}:443:127.0.0.1:18443", "-b", jar, "-c", jar,
            "--max-time", "25", "-w", "\n%{http_code}\n%{redirect_url}#"]
    body = None
    if data is not None:
        body = urlencode(data) if form else json.dumps(data)
        args += ["-H", "Content-Type: " + ("application/x-www-form-urlencoded" if form else "application/json"),
                 "--data-binary", "@-"]
    if key:
        if body is not None:
            raise ValueError("Calendar reads only")
        args += ["-H", "@-"]
        body = "Authorization: " + key + "\n"
    # bench.sh trims whitespace. Keep the final separator even without a redirect.
    raw = bench.sh(*args, url, stdin=body).removesuffix("#")
    content, status, location = ("\n" + raw).rsplit("\n", 2)
    if redirect and status in ("302", "303"):
        return location
    if not status.startswith("2"):
        raise RuntimeError(f"{dest.hostname}{dest.path}: HTTP {status}")
    return content if form else json.loads(content)


def register():
    fields = dict(provider="LOCAL", email="editor@example.org",
                  password=bench.env()["SERVICE_PASSWORD"], company="Riverside")
    request(POSTIZ + "/api/auth/register", fields)
    key = request(POSTIZ + "/api/user/self")["publicApi"]
    if not key:
        raise RuntimeError("The Postiz account has no API key")
    (STATE / "postiz-key").write_text(key)


def channels():
    return request(POSTIZ + "/api/public/v1/integrations", key=(STATE / "postiz-key").read_text())


class HiddenFields(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "input" and a.get("type") == "hidden" and "name" in a:
            self.fields.setdefault(a["name"], a.get("value", ""))


def start():
    if "POSTIZ_JWT_SECRET" in bench.env():
        raise RuntimeError("Start once on a fresh Mastodon bench; see bench/README.md")
    app = request(MASTODON + "/api/v1/apps", dict(
        client_name="Postiz bench", redirect_uris=CALLBACK,
        scopes="write:statuses profile write:media", website=POSTIZ))
    with (STATE / "env").open("a") as f:
        f.write("MASTODON_CLIENT_ID=" + app["client_id"] + "\n")
        f.write("MASTODON_CLIENT_SECRET=" + app["client_secret"] + "\n")
        f.write("POSTIZ_JWT_SECRET=" + secrets.token_hex(32) + "\n")
    bench.compose("up", "-d", "postiz")
    bench.wait(lambda: request(POSTIZ + "/api/integrations") is not None, seconds=240)
    register()


def connect():
    # Give the confirmed demo publisher a password for the OAuth consent page.
    password = secrets.token_hex(18)
    bench.compose("exec", "-T", "mastodon", "bundle", "exec", "rails", "runner", "-",
                  stdin=f"Account.find_local('bea').user.update!(password: '{password}')")
    login = MASTODON + "/auth/sign_in"
    form = HiddenFields()
    form.feed(request(login, form=True))
    fields = {"user[email]": "bea@example.org", "user[password]": password,
              "authenticity_token": form.fields["authenticity_token"]}
    request(login, fields, form=True, redirect=True)
    url = request(POSTIZ + "/api/integrations/social/mastodon")["url"]
    query = parse_qs(urlsplit(url).query)
    if (not url.startswith(MASTODON + "/oauth/authorize?")
            or query.get("redirect_uri") != [CALLBACK]
            or query.get("client_id") != [bench.env()["MASTODON_CLIENT_ID"]]):
        raise ValueError("Check Postiz OAuth configuration")
    consent = HiddenFields()
    consent.feed(request(url, form=True))
    consent.fields.pop("_method", None)
    callback = request(MASTODON + "/oauth/authorize", consent.fields, form=True, redirect=True)
    if not callback.startswith(CALLBACK + "?"):
        raise RuntimeError("The publisher did not authorize Postiz")
    params = parse_qs(urlsplit(callback).query)
    if params["state"] != query["state"]:
        raise ValueError("OAuth state mismatch")
    request(POSTIZ + "/api/integrations/social-connect/mastodon",
            dict(code=params["code"][0], state=params["state"][0], timezone="0"))
    channel, = channels()
    if channel["identifier"] != "mastodon" or channel["disabled"]:
        raise RuntimeError("Mastodon is not connected")
    (STATE / "postiz-channel").write_text(channel["id"])
    print("Postiz connected to the local Mastodon publisher")


if __name__ == "__main__":
    os.umask(0o077)
    start()
    connect()
