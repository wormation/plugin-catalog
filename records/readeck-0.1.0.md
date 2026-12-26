# Readeck 0.1.0

Tested on 2026-12-26 (UTC) in a fresh installation of the published Wormation
0.69.0 server, worker and Admin UI, with PostgreSQL 18 and an isolated
Readeck 0.23.6 instance behind Caddy with a trusted test CA. Downloaded the
single [GitHub release asset](https://github.com/wormation/plugin-readeck/releases/tag/v0.1.0),
checked its SHA-256 against GitHub and uploaded that exact unsigned package.

SHA-256: `4027347f975076a12f7eccaf904b12dcc1e45e8ba0ce40386eebcd3d2ead95a1`

## Requested access

- Both nodes need the selected Readeck API base URL and a Bearer credential.
  There are no preset hosts. Tenant destinations support self-hosted instances.
  Only the disposable network was approved for private HTTPS access.
- The main node uses HTTP, per-item expressions, batches and paged reads.
  Its 12 lookup grants cover bookmarks, labels, collections and highlights.
  The Files node has its own bookmark lookup. A request without lookup
  approval failed with `failed_precondition`; profile reads still worked.
- Files needs binary downloads for EPUB and Markdown and binary uploads
  with form-data for the eight file import actions.

## Results

| Test | Result |
|---|---|
| Test connection, server information and current profile | Succeeded with the test account. |
| Save three HTML pages and two labels | Each response returned a bookmark ID. A separate Readeck API read confirmed all three titles and their labels. |
| Sort by title and read two pages of size two | Three distinct bookmarks in order. Searching for `coast` returned one result. |
| Get a bookmark and mark it as a favorite | Direct API read confirmed `is_marked: true`. |
| Create, list and get a collection | The saved collection appeared in the list and could be selected by name. |
| Create a highlight and list highlights globally and by bookmark | Readeck returned the selected text and the same highlight ID on a separate read. |
| Article and synchronization | HTML and Markdown reads succeeded. The change list returned three items. Sync returned JSON, HTML and Markdown parts for a selected bookmark. |
| Files | EPUB and Markdown downloads produced binary references of 5,374 and 1,131 bytes. |
| All 13 lookup grants | Each returned choices. Bookmark search narrowed three choices to one. The highlight picker returned the correct text and ID for its parent bookmark. |
| Invalid token | `Readeck HTTP 401. Check the API token.` |
| Unknown bookmark | `Readeck HTTP 404. Check the API base URL and resource ID.` |
| Bench rate limit | `Readeck HTTP 429. Rate limited. Check Readeck before trying again.` |
| Bench outage | `Readeck HTTP 503. Check the instance and any changes before trying again.` |

The test token was absent from the saved flow, sampled outputs and errors,
and the server, worker, proxy and Readeck logs checked after the runs.
The [release workflow](https://github.com/wormation/plugin-readeck/actions/runs/52023239227)
verified the bundle. This is the first release, built with stable SDK 0.8.0.

## Interface

Selected the Readeck node, credential, Label resource and List labels
operation in the editor. Checked the sidebar and expanded view. Saved and
reopened the draft, connected Start and a final field selection, then ran it
in the editor. Both labels appeared with three bookmarks each. The two
screenshots show the saved form and the successful run with its output.

## Known gaps

- The demo flow was built during the check. The release includes no importable
  example. Some fields, including highlight offsets and date filters, need
  more guidance. The documentation lacks a troubleshooting section.
- File imports, sharing, OAuth client registration, cookbook extraction,
  deletion and several edit operations were not exercised. Large responses,
  file limits and operation against a previous release were not tested.
- OAuth device and token handling, token revocation and Wallabag import
  are outside this release's available operations.
