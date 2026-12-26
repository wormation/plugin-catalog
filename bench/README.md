# Test bench

Runs published Wormation images next to disposable services, so a plugin can be
tested like a user would run it. Everything stays on this computer.

You need Docker, `gh`, Python 3.11 or later and a `wormation` checkout next to this
repository with the Admin UI dependencies installed (for its `buf` command and API
definitions).

```sh
python3 bench/bench.py up wordpress paperless   # Wormation and the services
bench/setup.sh wordpress paperless              # accounts, tokens and sample data
python3 bench/bench.py down                     # removes everything, including data
```

Open Wormation at <http://127.0.0.1:18484>. `up` prints the login. Passwords and
tokens are created for each installation and kept in `bench/.state/`, which is not
committed.

| Service | Address in connections | Sign-in |
|---|---|---|
| `wordpress` | `https://wordpress.bench.test` | `ada` with `wp-ada`, contributor `bea` with `wp-bea` |
| `nextcloud` | `https://nextcloud.bench.test` | `ada` with `nc-token` |
| `paperless` | `https://paperless.bench.test` | `pl-token`, or `ada` with `SERVICE_PASSWORD` in `env` |
| `homeassistant` | `https://homeassistant.bench.test` | `ha-token` |
| `gitlab` | `https://gitlab.bench.test` | `API` or read-only `RO` in `gl-tokens` |
| `forgejo` | `https://forgejo.bench.test` | `fj-work` for repository checks, `fj-read` for missing scope, `fj-admin` for administration reads, `fj-extra` for notifications and the ActivityPub actor |
| `commerce` | `https://commerce.bench.test` | `co-token` |
| `nocodb` | `https://nocodb.bench.test` | `token` in `nocodb`, with the IDs of an empty table |
| `n8n` | `https://n8n.bench.test/api/v1` | Scoped, expiring keys from `n8n.api_key` (see below) |
| `mastodon` | `https://mastodon.bench.test` | `ada` reads and `bea` publishes (see below) |
| `postiz` | `https://postiz.bench.test/api/public/v1` | `postiz-key` and `postiz-channel` (see below) |
| `pelican` | `https://pelican.bench.test` | `application` and `client` in `pelican`, one for each API |

For Pelican, run `python3 bench/bench.py up pelican` and then `bench/setup.sh pelican`
once. The Panel uses SQLite and an in-memory mailer. The Application key can read
the picker sources and manage users and servers. The Client key belongs to a
subuser who can read server lists and request a stop, without startup access.
The Riverside node has three free ports and one assigned to a sample server.
There is no Wings daemon. Expect provisioning and power requests to fail.

`https://limit.bench.test` always answers HTTP 429 and `https://down.bench.test`
HTTP 503. Use them to check error messages.

GitLab and Commerce need much more memory than the others. Start only what you test.

`bench.py` also has functions for tests: `install` and `upload` for a release,
`credential`, `run` for a single node, `choices` for lookups, `test_credential` and
`upgrade`. Run tests for different tenants one after the other, because the scripts
share one session.

Pin a new version in `compose.yml` when you test against a newer service, and name
that version in the test record.

## Adobe Commerce on Mage-OS

Use a fresh bench with the local `commerce` image, including its mail sink.
The checks create products, customers, guest orders and sales documents, use
the offline check/money order method and verify mail inside the container.
The direct REST client needs curl with `--json`. Run `python3 tests/test_commerce.py`
for the offline inventory checks. Run the following from the catalog root:

```sh
export WORMATION_VERSION=v0.67.0
python3 bench/bench.py up commerce
bench/setup.sh commerce
plugin=../_plugins/plugin-adobe-commerce
gh release download v3.0.0 -R wormation/plugin-adobe-commerce -p '*.wormation-plugin' -O bench/.state/previous.wormation-plugin
echo 'd6c86910c7a81b6befdaf71675c623212c1a0ba605d1ccd00a83b35ee3e07889  bench/.state/previous.wormation-plugin' | shasum -a 256 -c -
gh release download v3.1.0 -R wormation/plugin-adobe-commerce -p '*.wormation-plugin' -O bench/.state/release.wormation-plugin
PYTHONPATH=bench python3 bench/commerce/check.py "$plugin" bench/.state/release.wormation-plugin \
  --previous bench/.state/previous.wormation-plugin \
  --release-sha256 e386ae162d5b86fbdc878a88727e7e7bb3333990436b568cccb46a07fb810d02
PYTHONPATH=bench python3 bench/commerce/pickers.py 3.1.0
PYTHONPATH=bench python3 bench/commerce/limits.py 3.1.0
```

The checkout needs the corresponding `v<version>` tag. The matrix exits
with `Coverage incomplete` on this edition. Inspect the report before
running the picker and limits checks. For a rehearsal use a local bundle
and omit `--release-sha256`. The example pins the component built on the
release runner; a different local digest requires a matching local example.
`--inventory-only` installs and
compares the legacy selector and 24 resource nodes with `src/ops/catalog.rs`
without creating shop fixtures. After the sales fixtures exist, `pickers.py`
reviews the route inventory and enables only the PaaS lookups under test.
It checks two product pages, two store views with different product names,
document numbers, customer ID projection, manual input and revocation.
It leaves the two Products routes enabled for editor checks. Allow for the
30-lookups-per-minute user limit before repeating the test.

The script approves only the access-token connection. Inspect
`bench/.state/commerce-<version>-<local|release|inventory>.json` even when it exits nonzero. Failures
and untested operations block complete coverage. Stock Mage-OS lacks several
routes, including the Import API and B2B. Its 4.2.0 invoice refund endpoint
can also reject an offline refund with a quantity type error. Check for
persisted side effects before retrying any write. The limits script runs
separately. It checks real attribute paging and uses temporary synthetic HTTP
responses and a byte counter under the shop's web root for transport tests.
These probes never count as successful imports.

Review the private matrix before copying any results into a record. Keep
secrets, mail, customer data and connection references out of public evidence.
Run `python3 bench/bench.py down` to remove the test accounts, flows, mail,
keys, volumes and private matrix.

## Forgejo

Use the reviewed checkout for the bundle. This test grants all declared
operations on a disposable installation, creates test accounts and performs
destructive writes. Never point it at production. It requires Docker, `curl`,
`ssh-keygen`, `gpg`, Python 3.11+, `uv`, Playwright Chromium and the core
checkout described above. Run from the catalog root, with no other
`plugin-bench` project or `bench/.state` present:

```sh
src=../_plugins/plugin-forgejo
bash bench/check-forgejo.sh "$src" "$src/target/forgejo-3.0.0.wormation-plugin" \
  "$src/target/baseline446/forgejo-2.0.0.wormation-plugin"
```

The script pins Wormation v0.67.1 by default for the inspector reopen fix.
If a separate Docker project
already occupies the default loopback ports or subnet, export `BENCH_UI_PORT`,
`BENCH_TLS_PORT` and `BENCH_SUBNET` with unused values first. Use a /24 subnet
reserved for this bench. The wrapper prints a private temporary directory,
copies just the results, limit measurements, lookup counts, form coverage, supplementary
checks and two screenshots, and removes the containers, volumes and
credentials on exit. Review the
evidence before sharing. A nonzero exit means the check is incomplete or
failed. Never merge receipts from separate executions or different builds.

The main instance and peer use Forgejo 17.0.4. Forgejo 15.0.2 exercises the
instance actor regression. The services share an internal network through
the TLS proxy. Private IP federation, Git hook editing and local migrations
are for these fixtures only. Only a comment is installed as the Git hook.
Runner RPCs produce a controlled failure, log and artifact without executing
workflow code. The peer accepts mirror updates and ActivityPub deliveries.
An independent read or delivery check verifies each write. Setup calls
cannot earn operation coverage. The signed-in UI check uses one pull request
whose database ID and local number differ.

`fj-seed` creates the initial fixtures. `fj-work` runs the example flows;
`fj-account` adds account, organization, package, notification and federation
access. `fj-reviewer` belongs to the second user. `fj-manage` is for the
administrator API, and `fj-flags` combines repository and administrator scopes
for repository flags. The peer and legacy token files belong to their own
instances. Never include these files or raw API responses in a record.

Version 3 retires `userCurrentPostKey` because Forgejo 17.0.4 rejects token
authentication for `POST /user/keys`. The matrix rejects that mapping and
requires all 454 supported operations (237 GET, 83 POST, 27 PUT, 22 PATCH,
85 DELETE). The admin API seeds a separate personal key for independent
read and delete checks. Setup requests never contribute coverage.

`forgejo.py` checks installed permissions against the manifest and selectors
against `src/routes.json`. It records one row per operation and checks choices
for short-lived records before deleting them. `forgejo_limits.py` measures the worker's
cumulative cgroup peak after each transfer or paged read. `forgejo_checks.py`
exercises the old draft, connection, failures, field grants and five imported
examples. It respects the host's lookup rate limit, requires a nonempty result
for each grant, and scans run data, logs and JSON evidence for the fixture
access tokens. `forgejo_ui.py` checks the pull request picker, a change of
repository and the scoped label picker after closing and reopening the inspector.
Its `--forms-only` pass compares field order and unclipped help with the installed
descriptors for every combination of operation, repository mode, payload mode
and upload mode in both inspectors. The drafts are disabled and never run. The
offline inventory and evidence checks run with `python3 tests/test_forgejo.py`.
Candidate results are local development evidence. Published catalog changes
require a separate verification of the released artifact.

## n8n Community Edition

Run `python3 bench/bench.py up n8n` and `bench/setup.sh n8n`. Setup creates an
owner and five inactive workflows, then revokes the setup key. Run this example
once on a fresh bench from the repository root with `PYTHONPATH=bench python3`.
It installs the published plugin without lookup grants and reads three pages:

```python
import bench
import n8n

bench.wait(lambda: any(w.get("online") for w in bench.call("SystemService/ListWorkers").get("workers", [])))
plugin, digest = bench.upload("wormation/plugin-n8n", "v0.1.2", lookups=False)
assert digest == "500cf65975c03a83c981723bb6deb6d508b108a81619fa38f6fe9ac938cab98e"
with n8n.api_key("workflow:list") as key:
    connection = bench.credential(plugin, "n8n API", "Roastery operations",
                                  origin="https://n8n.bench.test/api/v1", api_key=key)
    assert bench.test_credential(connection)["job"]["status"] == "succeeded"
    status, rows, error = bench.run(bench.node(plugin, "api"), {
        "credential": connection, "resource": "workflow", "operation": "getWorkflows",
        "limit": 2, "pages": 3,
    })
    assert status == "succeeded", error
    assert len(rows) == len({row["id"] for row in rows}) == 5
```

Keep the `with` block open while testing in the editor. On exit, the helper
revokes the key and the saved connection stops working. Each block signs in
once, so group related tests to avoid n8n's login rate limit. For other tests, pass
the [required scopes](https://github.com/wormation/plugin-n8n/blob/v0.1.2/OPERATIONS.md)
as separate arguments and approve the corresponding lookups in Wormation.
Run `python3 bench/bench.py down` to delete both databases and the test accounts.

## Mastodon

Run `python3 bench/bench.py up mastodon` and `bench/setup.sh mastodon` once on a
fresh bench. The web service, PostgreSQL and Redis share an internal network.
Only the HTTPS proxy connects it to the bench. No federation jobs run.

Setup creates two confirmed users with `tootctl` and 45 public posts by `ada`.
Both tokens have `read:accounts` for **Test connection**. Only `ada` has
`read:statuses` and only `bea` has `write:statuses`. Keep the tokens in the
disposable database. After installing the plugin, use this in a Python test
from the repository root (`plugin` is the result of `install` or the first
value returned by `upload`):

```python
from bench import bench

rows = bench.compose("exec", "-T", "mastodon-db", "psql", "-U", "mastodon", "-Atc", """
    SELECT a.username, t.token FROM oauth_access_tokens t
    JOIN users u ON u.id = t.resource_owner_id
    JOIN accounts a ON a.id = u.account_id
    WHERE t.revoked_at IS NULL
""")
credentials = {}
for row in rows.splitlines():
    user, token = row.split("|", 1)
    credentials[user] = bench.credential(plugin, "Mastodon account", f"Mastodon {user}",
                                        origin="https://mastodon.bench.test", token=token)
```

Look up `ada`, list 40 statuses and pass the last ID as **Max ID** to get the
remaining five. For writes, check `text`, `visibility`, `spoiler_text` and
`in_reply_to_id` in the `statuses` table. `python3 bench/bench.py down` removes
the database, tokens and posts.

## Postiz

Start with a fresh bench. The helper registers a local OAuth app on Mastodon,
starts Postiz, creates a disposable organization and connects `bea` as its
only channel. It needs `curl`. Run these commands from the repository root:

```sh
python3 bench/bench.py up mastodon
bench/setup.sh mastodon
python3 bench/postiz.py
```

Postiz runs its backend and orchestrator on an internal Docker network with
PostgreSQL, Redis and Temporal. It uses the Prisma CLI in the image so setup
works offline once Docker has the images. Postiz normally blocks private IPs.
The bench disables that check **only inside the isolated Postiz container**
to allow the local Mastodon OAuth exchange. Keep that network internal and
never copy this setting to a connected installation. TLS verification stays
on. Use the API for calendar checks; the Postiz web UI is not started.

Approve `postiz.bench.test` in Wormation. Use the address in the table for
both the credential and node. The API key and integration ID are in
`bench/.state/postiz-key` and `bench/.state/postiz-channel`. Run the plugin's
`smoke.json` with the bench reviewer, synthetic text and a future date.
Compare calendar entries before and after each decision, for example:

```python
# Run with PYTHONPATH=bench. Set the date range to include your test post.
from postiz import POSTIZ, STATE, request

path = "/api/public/v1/posts?startDate=2027-01-01T00:00:00Z&endDate=2027-02-01T00:00:00Z"
posts = request(POSTIZ + path, key=(STATE / "postiz-key").read_text())["posts"]
print([(post["id"], post["state"], post["publishDate"]) for post in posts])
```

Rejection must leave the calendar unchanged. Approval must add one `QUEUE`
entry with the receipt's ID and UTC time. Run `python3 bench/bench.py down`
to destroy both services, their credentials and all queued posts.
