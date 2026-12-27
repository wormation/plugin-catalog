# Magento Watch 0.3.0

On 2026-12-27, all 21 operations passed against the public Magento Watch API.
Both nodes worked without an account. The test used the single
[published bundle](https://github.com/wormation/plugin-magento-watch/releases/tag/v0.3.0)
on a fresh PostgreSQL 18 installation with the published Wormation v0.71.0
server, worker and Admin UI images (revision `2c675fde19531f0111ee4a8c38baa1f2afea6143`).
The download matched the artifact installed in [release CI](https://github.com/wormation/plugin-magento-watch/actions/runs/52104336963)
byte for byte.

| Asset | SHA-256 |
|---|---|
| `magento-watch-0.3.0.wormation-plugin` | `3977353e0a44e38c49c4077f5b10f69ec0532323e8847d10ab2e0b35ae87780f` |
| Embedded component | `47f2ebfff498147320a5bab17a365fc0493f230998e581a6d715e3a68c1a41a9` |

The [lockfile](https://github.com/wormation/plugin-magento-watch/blob/v0.3.0/Cargo.lock)
uses [SDK 0.10.0](https://github.com/wormation/plugin-sdk/releases/tag/v0.10.0),
the current stable release on the test date. The plugin uses protocol 0.3.0.

## Requested access

Both uploaded versions started disabled. The only destination is `magento.watch`.
Neither node requested a credential. The [manifest](https://github.com/wormation/plugin-magento-watch/blob/v0.3.0/manifest.toml)
separates the following permissions:

| Node | Purpose |
|---|---|
| Magento Watch | HTTP GETs for JSON reads, including the two full catalogs that exceed 2 MiB. Only those two public map lookups opt into 10 MiB. |
| Magento Watch Download | Binary downloads for Composer ZIPs and package diffs. The node has no general workflow HTTP grant. |
| Both | Five separately approved lookups per node. Manual IDs and expressions still work with lookups disabled. |

Revoking the host, a single field grant or the MCP token denied access.
Revoking the API patch picker left the download patch picker available. A
simulated older worker registration blocked public lookups until removed.

## Results

The [installed tests](https://github.com/wormation/plugin-magento-watch/blob/v0.3.0/installed.py)
ran each operation in [cases.json](https://github.com/wormation/plugin-magento-watch/blob/v0.3.0/cases.json)
with the downloaded component. Counts below are output items in this run.

| Group | Successful operations (items) |
|---|---|
| Releases | `getLatestVersion` (1), `getVersions` (28), `getSupportedVersions` (18), `getSecureVersions` (18), `getVersion` (1), `getVersionSecurity` (1) |
| Bulletins | `getSecurityBulletins` (17), `getSecurityBulletin` (1) |
| Quality patches | `getVersionPatches` (240), `getPatchSearch` (2), `getPatch` (1), `getPatches` (1,192) |
| Upstream fixes | `getVersionUpstreamFixes` (182), `getUpstreamFixSearch` (2), `getUpstreamFix` (1), `getUpstreamFixes` (365) |
| Service | `getHealth` (1) |
| Downloads | `getPatchComposerBundle`, `getPatchComposerFile`, `getUpstreamFixComposerBundle`, `getUpstreamFixComposerFile` (1 each) |

Both individual diffs matched their ZIP members byte for byte. The live
OpenAPI document matched the tagged snapshot. No operation offers paging.
The two ranked searches requested a limit of two; neither offers a next page.

All three [example flows](https://github.com/wormation/plugin-magento-watch/blob/v0.3.0/examples.json)
matched the installed component, imported, saved, reopened and ran successfully:
**EOL report**, **Bulletin alert** and **Find and download a patch for review**.

### Upgrade and restore

Installed [v0.2.0](https://github.com/wormation/plugin-magento-watch/releases/tag/v0.2.0)
first (`f2b092335cb85ebced4dc2f95f8109e3091622b7ab068bc7d1db04ec4c7b3cdd`).
Saved, published and ran a patch detail read and a mapped search-to-download
flow. After installing 0.3.0, both old flows ran unchanged. The draft upgrade
review preserved the configurations and mappings. The upgraded drafts,
unchanged published versions and restored drafts returned equivalent results,
including the stored ZIP digest.

### Errors

Unknown bulletin `APSB00-00` and version `9.9.9` both returned
“HTTP 404. Check the ID, release and package compatibility.”
The isolated HTTPS fixture produced these messages:

| Response | Message |
|---|---|
| 429 | HTTP 429. Wait before running again. |
| 502 | HTTP 502. The upstream patch is unavailable. Try again later. |
| 503 | HTTP 503. Check service health. |
| 302 | HTTP 302. Magento Watch redirected the request. Redirects are disabled. |
| 206 | HTTP 206. Check service health. |
| HTML or malformed JSON | Unexpected Magento Watch response. Check service health and the API version. |
| Stalled GET or oversized JSON | Request failed. Check magento.watch host approval, timeout and size limit. Try searching by release. |

No automatic retries or response body disclosures occurred. The fixture
rejected authorization headers, cookies and client labels. Public lookups
could not reach its private address. Revoking download access stopped the GET.

### Size limits

Replayed [stock.py](https://github.com/wormation/plugin-magento-watch/blob/v0.3.0/stock.py)
and [limits.py](https://github.com/wormation/plugin-magento-watch/blob/v0.3.0/limits.py)
with the release download, a server built from the v0.71.0 checkout and the
published v0.71.0 worker on an isolated Docker network. Worker cgroup peak:
401,453,056 bytes across the suite. The 64 MiB limit applies to total file
bytes per run.

- Fixed-length and chunked ZIPs and diffs passed at 67,108,863 and 67,108,864
  bytes. At 67,108,865 bytes the node reported “Download failed. Check grants,
  destination, timeout and 64 MiB total limit.” PostgreSQL checks compared
  each stored file's size, digest and run ID with its returned reference.
- Two 32 MiB files passed. One extra byte on the second file failed. Stopping
  on overflow or interruption left no stored objects. Collecting a declared
  overflow kept only the first valid reference. Sixteen inputs passed; 17
  failed before a GET with “Split downloads into at most 16 files”.
- Typed and raw reads preserved the full payload at 2 MiB for bulletins and
  10 MiB for each complete catalog. Each rejected one additional byte.

## Interface

All ten pickers returned distinct values. The API node found `2.4.9`,
detail version `2.4.7-p5`, `APSB24-40`, `AC-15054` and `magento2-41033`.
The download node found `2.4.7-p5`, `AC-10698`, `magento2-40884`,
`magento/module-google-gtag` and `magento/module-catalog`. An explicit MCP
lookup found `AC-10698` without a credential.

Both inspector layouts supported keyboard selection, manual input and
mapped parents. Opening the form did not start a search. Changing a version
or revoking access preserved the selected ID. Field help covers version
suffixes, ranking, package sources, mapping, immutable references and limits.
The screenshots show the version picker and the completed **Magento security
review** flow: selecting `2.4.7-p5` returned `vulnerable` and recommended
`2.4.7-p10` on the test date.

## Known gaps

- The package is unsigned. Review its provenance and permissions before enabling it.
- Size limits, outages and rate limiting were tested with controlled responses.
  The public service supplied the operation and lookup results.
- These read-only nodes download files for review. No patch was applied to a shop.
