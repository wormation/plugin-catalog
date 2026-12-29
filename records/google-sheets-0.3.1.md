# Google Sheets 0.3.1

Tested on 2026-12-29 against Google Sheets in a disposable installation
using the published Wormation v0.77.0 server, worker and Admin UI with
PostgreSQL 18. The account owner authorized the two version-specific Sheets
connections in Safari using the same Google OAuth app and the `spreadsheets`
scope. All test data went into a new tab in a test spreadsheet.

Uploaded [v0.3.0](https://github.com/wormation/plugin-google-sheets/releases/tag/v0.3.0)
first for the upgrade check. Installed [v0.3.1](https://github.com/wormation/plugin-google-sheets/releases/tag/v0.3.1)
through Marketplace. The v0.3.1 download, CI candidate, Marketplace preview
and installed origin matched. The release bundle is unsigned.
[CI](https://github.com/wormation/plugin-google-sheets/actions/runs/52485224894)
and [release verification](https://github.com/wormation/plugin-google-sheets/actions/runs/52485610631)
passed with SDK 0.12.0, the current stable release on the review date.

| Artifact | SHA-256 |
|---|---|
| v0.3.0 bundle | `c06993d45d0d2ec57f068a94bdca0fff9de48a71bb8ae0ec5cc08a7ce939474a` |
| v0.3.1 bundle | `6a5aec1e4df19d150a0ca564b82a10add287ed528fddef97aa3d6e8d67087be3` |
| v0.3.1 component | `a68cbf3aa4ad3df6f7a8aa22a04f200718b8dffa1dd1c7f95ae1024adaf125a6` |

## Requested access

The [manifest](https://github.com/wormation/plugin-google-sheets/blob/v0.3.1/manifest.toml)
matched the installed permission review. The installation started disabled
with no grants and no shared provider dependency. All five node pins and
both credential types matched the tagged examples.

| Request | Purpose and review |
|---|---|
| `accounts.google.com`, `oauth2.googleapis.com` | Consent, token exchange and refresh. |
| `sheets.googleapis.com` | The Sheets credential supports read-only GET with `spreadsheets.readonly` or GET, POST and PUT with `spreadsheets` under `/v4/spreadsheets`. Approved the Sheets credential and these three hosts. Left the optional HTTP alternative off. |
| `choices:tab`, `choices:columns`, `choices:sheetId` | Separately approved Sheets GETs for tab names, row 1 headers and title/ID pairs. The new picker requests only `sheets(properties(title,sheetId))`. |
| `www.googleapis.com` | The maintainer accepted this fourth host only for the separate permanent deletion node. Its `drive.file` credential checks file ID and MIME type before DELETE under `/drive/v3/files`. Both host and credential stayed disabled. |
| `callback-trigger` | The three row triggers accept events from the [Apps Script sender](https://github.com/wormation/plugin-google-sheets/blob/v0.3.1/RowEvents.gs). They have no Google credential. Callbacks stayed off. |

## Results

The following checks ran with v0.3.1 against Google. The previous version
created the uniquely named tab and its four headers for the upgrade check.

| Check | Observation |
|---|---|
| Lookups | With only tab and column grants, the tab ID lookup failed with `failed_precondition`. After separate approval, searches by spreadsheet URL and ID returned the same title and the numeric ID from the creation receipt. Column lookup returned Product, Category, Stock and Available in order. |
| Append | One JSON append reported 5,000 rows, four columns and 20,000 cells in `A2:D5001`. |
| Readback | Read `A1:D5001` and compared ten pages of 500 execution items to the submitted rows. Values, number and boolean types and absolute row numbers 2 through 5,001 matched. Sheets values reads have no page token. For larger sheets, [split the A1 range](https://github.com/wormation/plugin-google-sheets/blob/v0.3.1/README.md#troubleshooting). |
| Example | Imported [smoke.json](https://github.com/wormation/plugin-google-sheets/blob/v0.3.1/smoke.json), selected the authorized credential in the editor, saved and reopened the draft. The combined read of `A2:D6` mapped `Paper` from B2 through `values[0][1]`. |
| Inventory report | Saved and reopened a flow with mapped spreadsheet and tab inputs. Five data rows from `A1:D6` reached the final Edit Fields node. |
| Cleanup | Matched the tab ID to the creation receipt, deleted that tab alone and confirmed its absence with both name and ID lookups. Removed the disposable installation, database and local credentials. |

### Upgrade and restore

Saved, reopened, ran and published a v0.3.0 read with expressions for the
spreadsheet and range. After installing v0.3.1, selected its authorized
connection in the upgrade request. Wormation returned `Ready`. Applied the
reviewed patch, saved and reopened the draft. Only the version pin and
credential changed. The upgraded read and the restored v0.3.0 read returned
the same four header values as the original. No writes were replayed.

### Failures

- Missing tab: “Google rejected the request (400). Check the tab name, range and input values.”
- Unknown spreadsheet: “Google could not find the spreadsheet (404). Check the ID and sharing settings.”
- Across both versions, checked the failed node messages, 5,012 successful
  Sheets output items and server, worker and Admin UI logs for common OAuth
  token and client secret patterns. No matches were found.

## Interface

The connection preceded Operation in both the sidebar and expanded editor,
including keyboard navigation. In **Delete sheet**, searched **Sheet ID
(gid)** by title and selected the test tab. The saved ID matched Google's
creation receipt. Switching to **Delete rows or columns from sheet** kept
the ID and displayed the picker and one-based position help. Both
confirmations stayed off. This inspection draft never ran.

The form explains how to map a dynamic spreadsheet and tab, how to enter a
numeric ID including zero, and how to check the target after changing
spreadsheets. **Additional query parameters** gives read and JSON append
examples using `valueRenderOption` and `valueInputOption`. The screenshots
show the mapped inventory read and its five output rows.

The Sheets API requires a spreadsheet link or ID to start discovery.
Listing files would require Drive access. Trigger routing uses IDs from
the sender configuration and has no credential for lookups.

## Size limits

In addition to the live 5,000-row read, the [installed release tests](https://github.com/wormation/plugin-google-sheets/blob/v0.3.1/parity.py)
used simulated responses. Normal and raw reads accepted a 10 MiB padded
JSON response and rejected one extra byte. Output exceeding 100,000 items
failed. The [Rust tests](https://github.com/wormation/plugin-google-sheets/blob/v0.3.1/src/lib.rs#L1074-L1120)
filled serialized output to exactly 16 MiB across batch windows and checked
that the next item failed. The separate 2 MiB limit for other actions was
not tested at its boundary.

## Known gaps

- The [action and trigger tests](https://github.com/wormation/plugin-google-sheets/blob/v0.3.1/actions_test.py)
  used simulated transport for spreadsheet and tab creation, mapped updates,
  upsert, clear, row and column deletion, permanent file deletion and callbacks.
  These operations lack live coverage on v0.3.1.
- Read-only write rejection, rate limiting and outages were tested with
  fixtures. Revoked consent and a real unshared spreadsheet were not tested.
  The live 404 used a generated unknown ID.
