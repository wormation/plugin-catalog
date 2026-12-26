# Airtable 0.2.0

Tested on 2026-12-26 against a dedicated Airtable test table using the
published Wormation v0.68.0 server, worker and Admin UI with PostgreSQL 18.
Compared both downloaded bundles with their GitHub SHA-256 digests before
upload:

- [v0.1.0](https://github.com/wormation/plugin-airtable/releases/tag/v0.1.0):
  `2cfd3cd2d98368476d9e4527618f2c5a7ce343d96d97e64831d7a5b033d62956`
- [v0.2.0](https://github.com/wormation/plugin-airtable/releases/tag/v0.2.0):
  `819cd1cce550b8ed331deb4647709af8dba216f623b91424b69a38ab115aac13`

## Requested access

Both versions requested only `api.airtable.com` and an HTTP credential.
The [setup guide](https://github.com/wormation/plugin-airtable/blob/v0.2.0/README.md)
specifies an HTTP Bearer credential with origin `https://api.airtable.com`.
Limit the personal access token to the intended base. List needs
`data.records:read` and Create needs `data.records:write`. The node uses
expressions and batches for per-item requests and supports bodies up to
10 MiB. It requested no lookups. A different API origin failed validation.

## Results

Both operations passed against Airtable.

| Check | Observation |
|---|---|
| List records | A filter matching no rows returned one item containing `{"records":[]}`. Reads worked by table ID and by table name. |
| [Example flow](https://github.com/wormation/plugin-airtable/blob/v0.2.0/smoke.json) | Imported the tagged flow, bound the Bearer credential and supplied the base and table as input. The first record matched a direct GET and the page included an offset. |
| Create records | A literal JSON body created one row. Ten requests with mapped JSON each created ten rows and returned one response item containing ten records. |
| Paging | Filtered on a unique test prefix and selected only `Name`. Passed each offset to the next request with the same filter and page size. Pages contained 40, 40 and 21 distinct records. The last had no offset. |
| Independent verification | Direct Airtable API reads matched all 101 record IDs and names to the creation receipts. |
| Cleanup | Deleted only the 101 recorded IDs through the Airtable API. A fresh query found no matching rows. The three original records retained their IDs and content hashes. |

### Upgrade and restore

Saved, ran and published a v0.1.0 List node before installing v0.2.0. It
still ran with its original pin. Following the
[upgrade guide](https://github.com/wormation/plugin-airtable/blob/v0.2.0/README.md#breaking-upgrade-from-010),
enabled **Raw data (full response)** in the upgrade review. The review
returned `Ready`. Reopened the saved draft and restored the previous
revision. Each run returned status 200 and an empty `body.records` array.
The v0.2.0 default exposed `records` directly. A separate raw read returned
a record and continuation offset under `body`.

### Failures

- On v0.67.1 the example with a dummy token and a direct GET both returned
  401 `AUTHENTICATION_REQUIRED`. Check the token and Bearer credential.
- On v0.68.0 the identity endpoint returned 200 while List returned 403
  `INVALID_PERMISSIONS_OR_MODEL_NOT_FOUND` through the example and direct
  HTTP. After the owner adjusted permissions the same table returned 200.
  Unknown base and table identifiers also returned 403. Check the IDs,
  token scopes, base grant and account permissions.
- Selecting an unknown field returned 422 `UNKNOWN_FIELD_NAME`. Check the
  field name in the table. The node rejected a dot path segment, malformed
  JSON and an unsupported API origin before dispatch.
- The [release fixture](https://github.com/wormation/plugin-airtable/blob/v0.2.0/parity.py#L145-L146)
  simulates HTTP 429 and [checks failure and redaction](https://github.com/wormation/plugin-airtable/blob/v0.2.0/parity.py#L212-L246).
  Pause requests and respect the service's retry interval. The
  [unit tests](https://github.com/wormation/plugin-airtable/blob/v0.2.0/src/lib.rs#L513-L550)
  cover lost acknowledgements. If a write loses its reply, check the table
  before resubmitting to avoid duplicate rows.
- The token was absent from inspected execution results, errors and logs
  for the server, worker and Admin UI. Removed the disposable installation.

## Interface

Configured List records in the editor and executed a flow mapping the
base, table and filter from the previous step. The final step selected
three synthetic names and matched them to the creation receipts. The
screenshots show the mapped node and the resulting JSON.

## Known gaps

The table already held three records, so the empty result used a filter.
A separate read-only token was unavailable for a denied write. No outage or
rate limit was induced on Airtable. Near-limit responses remain untested
on the live installation. The release uses SDK 0.3.0.
