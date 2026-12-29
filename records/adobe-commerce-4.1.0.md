# Adobe Commerce 4.1.0

Version 4.1.0 adds a connection for shops that use OAuth 1.0a integrations.
The maintainer decided on 2026-12-29 to keep **Platinum** without repeating the
full test, because no operation changed. This record separates the results
from 4.1.0 from those carried over from the [4.0.0 test](adobe-commerce-4.0.0.md).

The [release workflow](https://github.com/wormation/plugin-adobe-commerce/actions/runs/52528897405)
ran the Rust tests and verified the package independently with Wormation
v0.78.0. The [lockfile](https://github.com/wormation/plugin-adobe-commerce/blob/v4.1.0/Cargo.lock)
pins SDK 0.13.0, current on the release date. The uploaded bundle is unsigned.

| SHA-256 | Value |
|---|---|
| [Single release asset](https://github.com/wormation/plugin-adobe-commerce/releases/tag/v4.1.0) | `d963f545730a31ea63f8a91701f0f5c362523b6024153d0b963fee0771acd1cb` |
| Component pinned in the [example](https://github.com/wormation/plugin-adobe-commerce/blob/v4.1.0/smoke.json) | `58c94ab7c3496dd4c4a23ca5129396bc7e50539d53806f3178ac50659b57f111` |

## Changes since 4.0.0

Compared the [two tags](https://github.com/wormation/plugin-adobe-commerce/compare/v4.0.0...v4.1.0).
The [operation catalog](https://github.com/wormation/plugin-adobe-commerce/blob/v4.1.0/src/ops/catalog.rs)
with its 151 operations, the form definitions in `src/schema.rs` and the HTTP
client are identical. These parts changed:

| Change | Effect |
|---|---|
| Credential type `oauth1` | The Wormation worker signs each request. The plugin uses the same shop routes as with an access token. |
| Shop lookups | Each serves both shop connection types. Names, paths and number of grants are unchanged. |
| Long searches | Eleven or more filter groups, filters or sort orders start at index 10. Shorter searches send the same parameters as before. |
| Labels, logo and SDK | New credential labels, the Adobe logo (4.0.1) and SDK 0.13.0 instead of 0.8.0. |

## Requested access

Reviewed the [manifest](https://github.com/wormation/plugin-adobe-commerce/blob/v4.1.0/manifest.toml).
Hosts, operations and the 72 shop and 48 SaaS lookups are the same as in 4.0.0.

| New permission | Purpose |
|---|---|
| OAuth 1.0a integration and its shop origin | Signs requests to the selected shop with HMAC-SHA256, or HMAC-SHA1 for older shops. The plugin never receives the consumer secret, access token or token secret. |

Wormation v0.78.0 or later is required on the server and all workers. See the
[upgrade notes](https://github.com/wormation/plugin-adobe-commerce/blob/v4.1.0/README.md#install).

## Results

Tested on 2026-12-29 with the released Wormation v0.78.0 images and Mage-OS
4.2.0. **The test used a local build made before the tag, not the
published bundle.** After that build only the README and the example's
component digest changed.

| Check | Result |
|---|---|
| Searches with 1, 10, 11 and 12 filter groups, 12 filters in one group and 12 sort orders | Expected products with OAuth 1.0a (HMAC-SHA256) and with an access token |
| Paging | Passed with both connection types |
| 17 shop pickers | Same values with both connection types |
| Inherited store code and a reversible write | Passed with OAuth 1.0a |
| HMAC-SHA1 on this shop | Rejected by the shop with HTTP 400 and explained in the connection test |
| Secrets | Not found in logs or unsealed database fields |

## Carried over from 4.0.0

Not repeated on 4.1.0: the [151 operations](adobe-commerce-4.0.0.md#operation-coverage),
[error messages](adobe-commerce-4.0.0.md#results), [example flow and remaining pickers](adobe-commerce-4.0.0.md#interface)
and [size limits](adobe-commerce-4.0.0.md#limits). The screenshots show 4.0.1, whose
forms are identical. The upgrade of a saved node from 4.0.x was not run.

## Known gaps

- Very long searches fail with HTTP 414 once the URL exceeds the web server's
  limit. On this shop OAuth 1.0a passed with 33 filter groups and failed with 36.
  An access token passed with 44 and failed with 48.
- OAuth 1.0a is untested on Magento 2.4.3-p1 and older, with HMAC-SHA1 accepted by
  the shop, with a shop in a subdirectory, with redirects and with the document,
  customer and cart pickers.
- The [gaps of 4.0.0](adobe-commerce-4.0.0.md#known-gaps) remain.
