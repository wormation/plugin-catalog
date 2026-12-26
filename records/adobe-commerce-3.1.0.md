# Adobe Commerce 3.1.0

Tested on 2026-12-26 with a new installation of the published
[Wormation v0.67.0](https://github.com/wormation/wormation/releases/tag/v0.67.0)
server, worker and Admin UI (revision `61da8e79`), PostgreSQL 18 and
Mage-OS 4.2.0 (Magento Open Source 2.4.9). The [bench](../bench/README.md#adobe-commerce-on-mage-os)
used an isolated network, HTTPS, synthetic data, offline payments and a local mail sink.

Downloaded the single [release bundle](https://github.com/wormation/plugin-adobe-commerce/releases/tag/v3.1.0)
and compared its SHA-256 with GitHub and an independent download:
`e386ae162d5b86fbdc878a88727e7e7bb3333990436b568cccb46a07fb810d02`.
The uploaded component matched the example's pin:
`8c495da60f8621afe92493a70cfa9628b1eab02481d38059e17ec031021ca3f3`.
The bundle is unsigned. The [release workflow](https://github.com/wormation/plugin-adobe-commerce/actions/runs/51871758396)
ran 59 tests and verified the package independently. The [lockfile](https://github.com/wormation/plugin-adobe-commerce/blob/v3.1.0/Cargo.lock)
pins [SDK 0.7.0](https://github.com/wormation/plugin-sdk/releases/tag/v0.7.0), current on the test date.

## Requested access

Compared the [manifest](https://github.com/wormation/plugin-adobe-commerce/blob/v3.1.0/manifest.toml)
with the installed declarations and the [lookup sources](https://github.com/wormation/plugin-adobe-commerce/blob/v3.1.0/src/pickers.rs).

| Request | Purpose and decision |
|---|---|
| Host of the selected connection and access token | Approved for the disposable shop. Its REST API serves the operations and shop pickers. |
| Cloud OAuth client and `ims-na1.adobelogin.com` | Cloud Service authentication only. Left both unapproved. |
| Store view codes | Optional GET to choose a store scope on each of the 24 resource nodes. |
| Products, attributes, categories, inventory and stores | Resolve SKUs, attribute codes, IDs, country and store codes. Category positions use the selected parent. |
| Sales, carts, customers and tax | Resolve document, order item, transaction, cart, customer, group and class IDs. Customer choices show only the ID. |
| Companies, roles, webhooks and event providers | Resolve IDs and hook names on supporting editions. Left unapproved. |

The 120 optional grants match 72 shop and 48 cloud routes. Each grant belongs to one
node and GET declaration. A shop route uses the connection's REST base and store;
cloud routes use the instance base. The legacy node keeps manual entry and requests
no lookups. The [picker checks](../bench/commerce/pickers.py) list the individual grants used.

## Results

The [operation check](../bench/commerce/check.py) compared all 159 IDs from the
[tagged operation catalog](https://github.com/wormation/plugin-adobe-commerce/blob/v3.1.0/src/ops/catalog.rs)
with the installed legacy selector. Each appeared on exactly one of the 24 new nodes.
The legacy form retained the names, types, defaults, visibility conditions and
option IDs of all 76 fields. A saved 3.0.0 node returned the same 12 products
before and after installing 3.1.0 alongside it.
Upgrading a saved draft through review, binding the corresponding shop
connection and restoring the previous revision also returned the same 12 rows.

**120 passed, one failed, 38 untested.** The table lists every passing
operation by prefix and suffix. The remaining 39 are under Known gaps.
The inventory check exits with `Coverage incomplete` until every row passes.

| Prefix | Passing operations |
|---|---|
| `rest`, `connection`, `module` | `rest.request`, `connection.test`, `module.list` |
| `website` | list, get, search, getByCode, storeGroups, defaultStoreGroup, storeViews |
| `storeGroup` | list, get, search, getByCode, storeViews, defaultStoreView, rootCategory |
| `storeView` | list, get, search, getByCode, active, config |
| `storeConfig`, `store` | `storeConfig.list`, `store.hierarchy`, `store.resolve` |
| Directory | `locale.list`, `timezone.list`, `country.list`, `country.get`, `region.list`, `currency.info` |
| `category` | tree, list, get, create, update, delete, move, products, assignProduct, updateProduct, removeProduct |
| `categoryAttribute` | list, get, options |
| `customer` | list, search, get, create, update, delete, confirm |
| `customerGroup` | list, get |
| `order` | list, latest, search, get, addComment, cancel, hold, unhold, create, save, updateAddress, sendEmail, getStatus, setStatus, comments, statusHistory, refund |
| Order details | `orderStatus.list`, `orderState.list`, `orderItem.list`, `orderItem.get` |
| `invoice` | list, get, create, save, sendEmail, comments, addComment |
| `creditMemo` | list, get, save, refund, sendEmail, comments, addComment |
| `transaction` | list (empty with offline payments) |
| `product` | list, get, media |
| Product metadata | `productType.list`, `productAttribute.list`, `productAttribute.get`, `productAttributeType.list`, `productLinkType.list`, `attributeSet.list`, `attributeSet.get` |
| Inventory | `stock.list`, `stock.get`, `stock.resolve`, `source.list`, `sourceSelectionAlgorithm.list` |
| `cart` | list, get, totals |
| `shipment` | list, get, create, save, addTrack, deleteTrack, sendEmail, comments, addComment |
| `taxClass` | list, get |

Independent shop reads confirmed writes. In particular, both shipments
had the right order and SKU. One had no comment and the other had exactly
`Packed`. The mail sink received the four sales messages and customer
confirmation. Offline order and credit memo refunds passed.

A bad token returned an authorization error. An unknown SKU returned 404.
The test endpoints returned 429 and 503, and the node reported both statuses.
An unconfirmed refund stopped at **Confirm financial action**. The shop
token was absent from checked results, errors and server, worker, proxy and
shop container logs. The selected SKU and label were absent from platform logs.

### Limits

The [limits script](../bench/commerce/limits.py) used the standard worker budget:
16 requests, 30 seconds, 128 MiB of guest memory and 32 MiB of output.
Sixteen single-row attribute pages from the shop matched one page of 16.
The next request failed with `plugin HTTP request limit reached`.
The following byte and row checks used synthetic endpoints on the disposable
server. They measure transport and processing limits only.

| Probe | Result |
|---|---|
| Single response and two-page product search | Verified complete responses at 2,097,151 and 2,097,152 bytes per page. Rejected 2,097,153. |
| Import request after JSON encoding or CSV base64 | Both reached 2,097,152 bytes. Rejected 2,097,153 JSON and 2,097,156 CSV before sending. Subsequent small requests succeeded. |
| Custom REST rows | Verified 100,000 rows from ten inputs in batches of 500. Rejected 100,001. |
| Custom REST strings | Verified 8, 12 and 14 MiB. Exactly 16 MiB exhausted WebAssembly fuel. One byte more hit the plugin's 16 MiB guard. A small follow-up succeeded. |

Split large responses into smaller runs. The documented 16 MiB ceiling can
exceed the available execution budget, depending on the data.

## Interface

Imported the release's [Products by price example](https://github.com/wormation/plugin-adobe-commerce/blob/v3.1.0/smoke.json)
without a saved credential, selected a demo connection, saved and ran it in the
editor. The `sku~DEMO-*` filter returned 12 distinct rows in three pages
of five, five and two. The output contained SKU, name and price, from
`DEMO-12` at 8 to `DEMO-01` at 19. The screenshots show the open picker,
completed flow and output table from this installation.

Reviewed the installed resource fields and [inline help](https://github.com/wormation/plugin-adobe-commerce/blob/v3.1.0/src/schema.rs).
The form explains filter syntax, sorting, page limits, `total_count`,
store overrides, document numbers, placeholders, JSON bodies, import options,
output modes and financial confirmation. Use the resource nodes for this
guidance and pickers. The compatibility node retains its older form.

Approved 16 shop routes for direct picker checks, then kept only the two
Products grants for the editor. Opening either inspector made no lookup.
Explicit paging returned 25 then six distinct products. The shop received
`searchCriteria%5BcurrentPage%5D=2&searchCriteria%5BpageSize%5D=25`
under both `/rest/default/V1/products` and `/rest/outlet/V1/products`.
Selecting `PICK-26` returned the matching localized product name in each store.
Checked inherited scope, explicit codes, `/` and `all`. A stale page token,
expression parent, unrelated operation and missing or revoked approval failed.
Manual input still ran after revocation.

Order entity ID `1` matched document number `000000001` for shipment
creation. Checked shipment, invoice, credit memo, order item, attribute,
stock, tax class, category, sibling, customer, group and store view choices.
The customer result contained only its ID as label and value.

## Known gaps

- **Failed: `invoice.refund`.** HTTP 400: `QuantityValidator::isValidDecimalRefundQty(): Argument #2 ($itemQty) must be of type float, string given`.
  A direct offline POST to `V1/invoice/{id}/refund` on a fresh invoice
  reproduced the error. Both orders stayed in processing with zero refunded
  and no credit memo. Check the shop before retrying any financial action.
- **38 untested operations** on this edition (340 enabled modules):

| Needed | Untested operation IDs (braces group suffixes) |
|---|---|
| Writable store routes | `website.{update,delete}`, `storeGroup.{update,delete}`, `storeView.{update,delete}` |
| Payment gateway and carrier sandboxes | `invoice.{capture,void}`, `transaction.get`, `shipment.label` |
| Service supporting cancellation | `creditMemo.cancel` |
| B2B | `company.{list,get,create,update,delete}`, `companyRole.{list,get}`, `companyCredit.{get,history,increase,decrease}`, `purchaseOrderCart.{totals,shippingMethods,paymentInfo}` |
| Webhooks and Adobe I/O Events | `webhook.{list,supportedList,get,subscribe,unsubscribe}`, `event.{checkConfiguration,supportedList}`, `eventProvider.{list,get,create,delete}` |
| Import API | `import.{json,csv}` |

The test used Mage-OS only. Cloud authentication, IMS refresh and cloud
lookups remain unverified. Enter address, tracking, purchase order cart
and credit profile IDs manually where there is no suitable list.
On Wormation 0.67.0, changing scope while the inspector stays open clears
a picked SKU and retains manual input. Closing and reopening the inspector
first leaves the SKU in place. Recheck saved IDs after changing stores or
connections. See [troubleshooting](https://github.com/wormation/plugin-adobe-commerce/blob/v3.1.0/README.md#troubleshooting).
