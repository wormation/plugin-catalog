# Adobe Commerce 4.0.0

**All 151 operations passed across the supported editions.** The published
bundle passed 124 operations with no failures. The remaining 27 passed on
v4.0.0 candidates. See [Operation coverage](#operation-coverage) for the
breakdown by environment and build.

Tested on 2026-12-26 in a fresh installation of [Wormation v0.68.0](https://github.com/wormation/wormation/releases/tag/v0.68.0)
using the released server, worker and Admin UI images at revision `198108a6`,
PostgreSQL 18 and Mage-OS 4.2.0 (Magento 2.4.9). The isolated [shop](../bench/README.md#adobe-commerce-on-mage-os)
used HTTPS, synthetic data and a mail sink.

The [release workflow](https://github.com/wormation/plugin-adobe-commerce/actions/runs/51994975424)
ran 64 Rust tests and verified the package independently. The [lockfile](https://github.com/wormation/plugin-adobe-commerce/blob/v4.0.0/Cargo.lock)
pins SDK 0.8.0, current on the test date. The signed tag points to `0bb2d2b`.
The uploaded bundle is unsigned.

| SHA-256 | Value |
|---|---|
| [Single release asset](https://github.com/wormation/plugin-adobe-commerce/releases/tag/v4.0.0) | `c165cc15968b1e853349d8208df200fcbf8e125d32aa1784fa80f8312c253b33` |
| Component pinned in the [example](https://github.com/wormation/plugin-adobe-commerce/blob/v4.0.0/smoke.json) | `1f212bb2ed1622f474bef678c50cba71d0e6ca83c366bd635c60621afa90085b` |

## Operation coverage

The maintainer accepted the combined service checks for `all-operations`
on v4.0.0. Each row counts distinct IDs from the [tagged operation catalog](https://github.com/wormation/plugin-adobe-commerce/blob/v4.0.0/src/ops/catalog.rs).
Where tests overlapped, the published bundle takes precedence. The four
provider operations count once under PaaS.

| Environment | Component tested | Operations counted |
|---|---|---:|
| [Stock Mage-OS 4.2.0](#results) | Installed release | 123 |
| [Mage-OS with the local payment method](#results) | Installed release, `invoice.capture` | 1 |
| [Adobe Commerce 2.4.8-p5](#earlier-v4-checks) | Installed v4.0.0 candidates, three purchase order cart and four event provider operations | 7 |
| [Adobe Commerce SaaS sandbox](#earlier-v4-checks) | Linked v4.0.0 candidate, 11 company, five webhook, two event and two import operations | 20 |
| **Distinct IDs** | **124 published + 27 candidate** | **151** |

This covers each named operation on a supporting service. It does not claim
every operation works on every edition, or that the published binary ran
all 151. Only the published asset above is eligible for installation.

## Requested access

Reviewed the [manifest](https://github.com/wormation/plugin-adobe-commerce/blob/v4.0.0/manifest.toml)
and [picker definitions](https://github.com/wormation/plugin-adobe-commerce/blob/v4.0.0/src/pickers.rs).
Both connection types are bundled. Automatic retries are disabled.

| Permission | Purpose |
|---|---|
| Access token and its shop origin | Calls the shop's REST API. Only disposable shop credentials were approved in the release bench. |
| SaaS OAuth client and `ims-na1.adobelogin.com` | Adobe IMS token exchange for the selected SaaS instance. Left unapproved in this installation. |
| 72 shop and 48 SaaS GET lookups | Each requires a separate grant on its resource node. Store codes select the scope. Catalog, order, customer and configuration choices supply IDs, codes and SKUs. Customer choices show only IDs. Companies, roles, hook names and provider IDs require the corresponding extensions. |

The API node has no lookup grants. A workflow can still use literal IDs.
See the [migration guide](https://github.com/wormation/plugin-adobe-commerce/blob/v4.0.0/README.md#install)
before upgrading. Keep pinned v3 flows enabled and review steps that void
invoices, cancel credit memos or modify websites, store groups or store views.
On Mage-OS a void reached the payment method and returned success while the
invoice and authorization remained open. Reconcile before any further action.

## Results

The [inventory check](../bench/commerce/check.py) compared the 151 operations
in the [tagged source](https://github.com/wormation/plugin-adobe-commerce/blob/v4.0.0/src/ops/catalog.rs)
with the installed API selector and all 24 resource nodes. Every retained ID
appeared once on its original resource. The only differences from v3.1.0 were
the eight documented removals. Upgrading a saved product read from v3.1.0
through normal review and restoring it gave the same 12 products each time.

**Stock shop: 123 passed, 0 failed, 28 untested.** The 340-module installation
does not cover online payment capture or the 27 operations listed under
[Earlier v4 checks](#earlier-v4-checks). The stock matrix exits with
`Coverage incomplete`. These are the passing operations, grouped by prefix:

| Prefix | Passing suffixes |
|---|---|
| `rest`, `connection`, `module` | `rest.request`, `connection.test`, `module.list` |
| `website` | list, get, search, getByCode, storeGroups, defaultStoreGroup, storeViews |
| `storeGroup` | list, get, search, getByCode, storeViews, defaultStoreView, rootCategory |
| `storeView` | list, get, search, getByCode, active, config |
| Store and directory | `storeConfig.list`, `store.hierarchy`, `store.resolve`, `locale.list`, `timezone.list`, `country.list`, `country.get`, `region.list`, `currency.info` |
| `category` | tree, list, get, create, update, delete, move, products, assignProduct, updateProduct, removeProduct |
| `categoryAttribute` | list, get, options |
| `customer` | list, search, get, create, update, delete, confirm |
| `customerGroup` | list, get |
| `order` | list, latest, search, get, addComment, cancel, hold, unhold, create, save, updateAddress, sendEmail, getStatus, setStatus, comments, statusHistory, refund |
| Order details | `orderStatus.list`, `orderState.list`, `orderItem.list`, `orderItem.get` |
| `invoice` | list, get, create, save, sendEmail, comments, addComment, refund |
| `creditMemo` | list, get, save, refund, sendEmail, comments, addComment |
| `transaction` | list, get |
| `product` | list, get, media |
| Product metadata | `productType.list`, `productLinkType.list`, `productAttribute.list`, `productAttribute.get`, `productAttributeType.list`, `attributeSet.list`, `attributeSet.get` |
| Inventory | `stock.list`, `stock.get`, `stock.resolve`, `source.list`, `sourceSelectionAlgorithm.list` |
| `cart` | list, get, totals |
| `shipment` | list, get, create, label, save, addTrack, deleteTrack, sendEmail, comments, addComment |
| `taxClass` | list, get |

Shop reads confirmed the order, SKU and comments for two shipments. The
label matched the stored ZPL bytes. Five messages reached the mail sink.
The transaction matched a capture notification registered locally with
Magento Sales. The offline invoice refund covered one of two units,
excluding shipping. The memo, invoice and order agreed on 19 out of 48.
Full refunds on Mage-OS 4.2.0 have a [known quantity validation issue](https://github.com/magento/magento2/issues/40302).
No external gateway or carrier was contacted.

The node reported an invalid token, unknown SKU (404), rate limit (429)
and outage (503). An unconfirmed refund stopped at `Confirm financial action`.
The shop token was absent from checked results and error messages and from
the server, worker, proxy and shop logs.

**Additional pass: `invoice.capture`.** On the same published bundle,
the [test payment method](https://github.com/wormation/plugin-adobe-commerce/tree/v4.0.0/fixtures/magento)
recorded a single full capture against an open USD 24 authorization. The
Invoices node returned the expected invoice ID and `true`. Independent
reads confirmed a paid invoice, USD 24 paid, zero due, a closed authorization
and a linked capture transaction matching the payment ledger.

## Interface

Imported [Products by price](https://github.com/wormation/plugin-adobe-commerce/blob/v4.0.0/smoke.json)
in the Admin UI, bound a disposable shop connection and ran the saved draft.
The `sku~DEMO-*` filter returned five, five and two rows. All 12 SKUs were
distinct and sorted by price, from `DEMO-12` at 8 to `DEMO-01` at 19.
The included Set step still uses the deprecated v1 behavior on 0.68.0.
Its output matched SKU, name and price for each item.

The expanded Products form explained filters, page size, result limits and
response projection. The [resource forms](https://github.com/wormation/plugin-adobe-commerce/blob/v4.0.0/src/schema.rs)
also explain store scope, ID modes, JSON inputs, import settings and financial
confirmation. Opening the example did not trigger any lookups.

The [picker checks](../bench/commerce/pickers.py) exercised 68 shop grants.
The four remaining shop grants require companies, roles, webhooks and event
providers. The inspector and expanded view each loaded two pages only on
request, with 25 and six distinct products. Each choice displayed its SKU once.
Changing stores or connections after closing and reopening the inspector
cleared the selected SKU. A manual value survived. The saved flow contained
only `PICK-26` for the selection and returned `Outlet product 26`.
Revocation blocked the lookup and left manual execution available.
Order ID `1` and document number `000000001` identified the same order.

## Limits

On stock workers, 16 single-row attribute pages matched one page of 16.
Request 17 hit the HTTP request limit. The [byte and row probes](../bench/commerce/limits.py)
used temporary endpoints. They test transport limits independently of
the import service.

| Probe | Result |
|---|---|
| Single response and each page of a two-page search | 2,097,151 and 2,097,152 bytes complete. 2,097,153 rejected. |
| Encoded import body | JSON and base64 CSV reached 2,097,152 bytes. 2,097,153 JSON and 2,097,156 CSV rejected before sending. |
| Aggregate REST rows | 100,000 complete; 100,001 rejected. |
| Aggregate REST bytes | 8, 12 and 14 MiB complete. Exactly 16 MiB exhausted WebAssembly fuel. One additional byte triggered the explicit size guard. |

Small follow-up requests succeeded. Split large responses into smaller runs
because the worker can exhaust its execution budget before the size limit.

## Earlier v4 checks

The installed PaaS and linked SaaS runs used the v4.0.0 candidate before
`invoice.void` was removed. Its component SHA-256 was
`9e36c5ec4be80048408477c60645d456ade3a006c1193b2dbecf8a42b51e37c0`.
The four provider operations also passed on the local build of the final
source, component SHA-256
`dca20e3317c52e89a67cd88c1c59759f716559eeba1c9c7b789e65b22fcda810`.
That build and the published Linux bundle had identical manifests.

**How we checked the candidate against the tag.** In an isolated checkout of
`v4.0.0`, `sh build.sh` with Rust 1.99.0 on `aarch64-apple-darwin` and
`wasm-tools` 1.264.0 reproduced the final local digest above. Restoring just
the `invoice.void` declaration in `src/ops/catalog.rs` and its POST dispatch
in `src/ops/sales.rs` from v3.1.0, then rebuilding, reproduced the earlier
candidate digest exactly. No changes to the 27 operations were needed.
This comparison explains why their service results apply to the retained
operations. The published Linux component has its own digest.

| Environment | Earlier successful operations and observations |
|---|---|
| Installed Adobe Commerce 2.4.8-p5 with B2B | `purchaseOrderCart.{totals,shippingMethods,paymentInfo}` used a buyer's pending purchase order. EUR 19 plus 5 shipping matched the quote, address, flat rate and available check/money order method. |
| Installed Adobe Commerce 2.4.8-p5 | `eventProvider.{list,get,create,delete}` used an isolated registration. The final local build also passed all four. An OAuth signing proxy restricted writes to the test record. Independent signed reads and database counts matched 0 → 1 → 0. No external delivery. |
| Linked Adobe Commerce SaaS | `company.{list,get,create,update,delete}`, `companyRole.{list,get}`, `companyCredit.{get,history,increase,decrease}`. Checked company association and legal name, two roles and a synthetic company's balance and ledger at 0 → 1 → 0. Removed test records. |
| Linked Adobe Commerce SaaS | `webhook.{list,supportedList,subscribe,get,unsubscribe}`, `event.{checkConfiguration,supportedList}`. Verified the temporary subscription and removal, event configuration and supported events. No delivery test. |
| Linked Adobe Commerce SaaS | `import.{json,csv}`. JSON from items, JSON from a field and CSV each created one disabled product. Checked SKU, name, price and status before deletion and verified absence afterwards. |

## Known gaps

The [sandbox checks](../bench/commerce/saas.py) used a development link.
Installed-package IMS renewal and SaaS picker behavior remain unverified.
The single-shop matrix still reports incomplete coverage by design.
