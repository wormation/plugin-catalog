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
For invoice refunds the bench registers a synthetic capture notification
in Magento Sales with the built-in `paypal_express` method, which permits
refunds. No gateway credentials are configured. It reads the resulting
transaction and refunds one of two units **offline**, excluding shipping.
It also saves a test ZPL label through the shipment repository and checks
the label returned by the dedicated operation. These checks cover stored
data retrieval; they do not exercise payment capture, void or carrier booking.
The direct REST client needs curl with `--json`. Run `python3 tests/test_commerce.py`
for the offline inventory checks. Run the following from the catalog root:

```sh
export WORMATION_VERSION=v0.68.0
python3 bench/bench.py up commerce
bench/setup.sh commerce
plugin=../_plugins/plugin-adobe-commerce
gh release download v3.1.0 -R wormation/plugin-adobe-commerce -p '*.wormation-plugin' -O bench/.state/previous.wormation-plugin
echo 'e386ae162d5b86fbdc878a88727e7e7bb3333990436b568cccb46a07fb810d02  bench/.state/previous.wormation-plugin' | shasum -a 256 -c -
gh release download v4.0.0 -R wormation/plugin-adobe-commerce -p '*.wormation-plugin' -O bench/.state/release.wormation-plugin
PYTHONPATH=bench python3 bench/commerce/check.py "$plugin" bench/.state/release.wormation-plugin \
  --previous bench/.state/previous.wormation-plugin \
  --release-sha256 c165cc15968b1e853349d8208df200fcbf8e125d32aa1784fa80f8312c253b33
PYTHONPATH=bench python3 bench/commerce/pickers.py 4.0.0
PYTHONPATH=bench python3 bench/commerce/limits.py 4.0.0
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
30-lookups-per-minute user limit before repeating the test. The script
paces its requests and expects a fresh shop with IDs starting at 1.

The script approves only the access-token connection. Inspect
`bench/.state/commerce-<version>-<local|release|inventory>.json` even when it exits nonzero. Failures
and untested operations block complete coverage. Stock Mage-OS lacks several
routes, including the Import API and B2B. Its 4.2.0 invoice refund endpoint
can also reject a full offline refund with a quantity type error. Check for
persisted side effects before retrying any write. The limits script runs
separately. It checks real attribute paging and uses temporary synthetic HTTP
responses and a byte counter under the shop's web root for transport tests.
These probes never count as successful imports.

The inventory expects 159 operations for v3 and 151 for v4. Only v3
includes invoice void, credit memo cancellation and the update and delete operations for
websites, store groups and store views. For v3 the sales check creates a
separate **pending** credit memo through the shop's invoice factory and
memo repository. It calls `creditMemo.cancel`
once with confirmation and reads the memo, order and invoice again, even
on HTTP failure. Only a successful node result and a transition from
pending (1) to canceled (3) with zero refunded count as a pass. Stock
Mage-OS 4.2.0 returns HTTP 400 here. The matrix records this as `failed`.

To test a **full** invoice refund separately, use a fresh disposable bench.
After setup, apply only the validator from the
[Magento fix](https://github.com/magento/magento2/commit/064a8d3c082fae0d698006a793eb00b4e977adaf)
inside that container. Check both file digests:

```sh
(
  set -e
  validator=Model/Order/Creditmemo/Validation/QuantityValidator.php
  target=vendor/mage-os/module-sales/$validator
  commit=064a8d3c082fae0d698006a793eb00b4e977adaf
  echo "6a5ac7355a8fdbdd63260fce71ee3c8b96897e1c3be34be0622fa6b11b72b0ba  $target" |
    docker exec -i plugin-bench-commerce-1 sha256sum -c -
  curl -fsSL "https://raw.githubusercontent.com/magento/magento2/$commit/app/code/Magento/Sales/$validator" \
    -o bench/.state/QuantityValidator.php
  echo '0e0633b40d28d2466a9b695fa8af4294e883deb28543a932d39b821446c14a39  bench/.state/QuantityValidator.php' |
    shasum -a 256 -c -
  docker cp bench/.state/QuantityValidator.php "plugin-bench-commerce-1:/var/www/html/$target"
)
```

Run the same `check.py` command with `--full-refund`. It creates a new
order, includes shipping, and writes a separate `-full.json` matrix.
Record the validator digest and keep patched results separate from stock.
Never apply this bench procedure to a deployed shop.

Review the private matrix before copying any results into a record. Keep
secrets, mail, customer data and connection references out of public evidence.
Run `python3 bench/bench.py down` to remove the test accounts, flows, mail,
keys, volumes and private matrix.

## Adobe Commerce invoice capture and legacy v3 void

For a separate payment run use the plugin checkout's
`fixtures/magento/README.md`. It includes `Wormation_TestHelper`, an
opt-in local payment method for the disposable shop, and a verifier for
the installed Invoices node. Use a fresh bench and keep the resulting
`bench/.state/payments-<version>.json` separate from the stock matrix.
Confirm the bundle digest matches before combining evidence. Require both
the payment record and the persisted Magento transaction and document
changes. Only v3 runs the void check. On Mage-OS 4.2.0 capture passed, while void returned success
without persisting the invoice and transaction changes.

## Adobe Commerce B2B purchase order carts

Use an approved disposable Adobe Commerce PaaS shop (verified on 2.4.8-p5
with B2B 1.5.2-p5), HTTPS with a trusted CA and an isolated Wormation bench.
For DDEV, resolve the shop hostname to the router from the worker and allow
only that private router address. Keep local CA private keys outside the bench.

1. Snapshot the shop. Check `app:config:status` and `setup:db:status`. Record the
   website settings for companies and purchase orders, then enable both for
   the test website. Use a mail sink.
2. Create a synthetic buyer with a saved US address and an approved company
   with purchase orders enabled. Use a single in-stock physical SKU priced at
   19, quantity one, no tax or discount, flat-rate shipping 5 and check/money
   order (`checkmo`). Create the pending purchase order through Commerce's
   `PurchaseOrderProcessor::createPurchaseOrder` with the buyer's cart.
   Stop before approval or conversion to a sales order.
3. Independently read the purchase order, quote, quote item and saved address.
   Check the creator, company, inactive quote, pending status, selected methods,
   currency and total 24. Use the **quote ID** for `cart`, the **quote item ID**
   for `item_id` and the buyer's **customer address ID** for `address`.
4. Bind the buyer's short-lived customer token to a dedicated installed PaaS
   account. The three routes require `self`. Use `PYTHONPATH=bench` and call
   `commerce.purchase_order.verify(plugin, buyer, cart, address, digest=expected_component_sha256, item_id=item_id)`
   with the installed plugin and the account ID. The helper checks the
   installed component pin and all three named operations. It assumes EUR
   unless `currency` is specified. Keep tokens out of code, arguments and logs.
5. Confirm the PO is still pending with no order, invoice or transaction.
   Revoke the buyer token, delete only the synthetic fixtures and captured mail,
   check for leftover stock rows, restore the website settings and remove the
   disposable bench. Keep the results separate for each digest.

## Adobe Commerce PaaS event provider registrations

Use an isolated PaaS test shop with `Magento_AdobeCommerceEventsClient`,
event delivery disabled, no subscriptions and an empty provider list. On
2.4.8-p5 the shop can persist a registration without workspace credentials.
This tests the Commerce registry only. Do not copy a live workspace export
into a node or change a configured provider.

1. Verify `GET /rest/V1/eventing/eventProvider` returns `[]` and the
   `event_provider` table is empty. Grant only the provider list, edit and
   delete requests. If the integration requires OAuth 1.0a, use a temporary
   signing proxy restricted to this path and fixture. Forward the original
   method, path, body, status and response. Record the authentication setup.
2. On the installed Events node, check `eventProvider.list` is empty. Run
   `eventProvider.create` once with `data` containing a fresh UUID as
   `provider_id`, a unique `instance_id`, `label` and `description`.
   Omit `workspace_configuration`. Stop if the shop requires a workspace.
3. Match all four fields in the response, a direct authenticated GET and
   `eventProvider.get` and `.list`. Check the database has exactly one row
   matching the provider and instance IDs with an empty workspace.
4. Delete only that registration through `eventProvider.delete` using
   `provider_id`, not the database row ID. Verify `result: true`, an empty
   direct GET list and zero database rows. If interrupted, inspect the shop
   before cleanup. Remove the proxy, credentials and bench.

## Adobe Commerce SaaS sandbox

Run `commerce/saas.py` only on a dedicated, approved Adobe sandbox with test
mail delivery and no live downstream integrations. Use a disposable Wormation
bench and a reviewed, installed package for release evidence. Enable the SaaS
credential, IMS host and individual SaaS lookups after review. Bind a new
sandbox account to a Products node in a test flow with a Start trigger.
The checks use unsaved two-node drafts. Normal run history can contain shop
data, including event provider configuration. Keep it private.

The sandbox needs the Default product attribute set, US region 32, customer
group 1, a company role, Webhooks and a configured I/O provider. The checks
create disabled products, a conditional non-required webhook with a reserved
`.invalid` URL, an `example.test` customer and a company. Credit tests adjust
only that company's balance by +1 then −1. The checks verify the ledger and
remove the fixtures. If interrupted, inspect the printed synthetic identifiers
and reconcile any outstanding writes before starting a new run.

Set `FLOW_ID`, `ACCOUNT_ID` and `COMPONENT_SHA256` privately, then run from
the catalog root with the authenticated bench configured:

```sh
PYTHONPATH=bench python3 - <<'PY'
import os
import bench
from commerce.saas import Sandbox
digest = os.environ["COMPONENT_SHA256"]
plugin, = [p for p in bench.call("PluginService/ListPlugins")["plugins"]
           if p["package"] == "adobe-commerce" and p["digest"] == digest]
flow = bench.call("FlowService/GetFlow", id=os.environ["FLOW_ID"])["flow"]
account, = [c for c in bench.call("CredentialService/ListCredentials")["credentials"]
            if c["id"] == os.environ["ACCOUNT_ID"]]
shop = Sandbox(flow, account, digest, installed=plugin)
shop.verify()
print(shop.pickers())
PY
```

For development, an authenticated local test session can call
`Sandbox(flow, account, digest)` with a linked account and linked component
digest. Report these results separately. The [v4.0.0 assessment](../records/adobe-commerce-4.0.0.md#operation-coverage)
explains which candidate checks the maintainer accepted for operation
coverage. Keep the published bundle's own pass count and digest intact.
The picker sweep reports empty and error responses separately from
populated choices. Inspect the returned
values against independent reads before awarding picker coverage.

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
