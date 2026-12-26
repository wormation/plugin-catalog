# Todoist 0.1.1

Tested against Todoist on 2026-12-26 in a fresh installation with the
published Wormation v0.68.0 server, worker and Admin UI images and
PostgreSQL 18. Downloaded both GitHub releases and verified their SHA-256
digests before uploading them.

| Release | Bundle SHA-256 |
|---|---|
| [v0.1.1](https://github.com/wormation/plugin-todoist/releases/tag/v0.1.1) | `53dd510293d5a0471bd25996557e942915540c35e1e186caf768f054ec33626d` |
| [v0.1.0](https://github.com/wormation/plugin-todoist/releases/tag/v0.1.0) | `1fb3eaf516ae1e170c9331df8bcd9cec8d623002f02dabea61ee5d0540dd1190` |

## Requested access

The only host is `api.todoist.com`. The node reads tasks and sends create
commands to Todoist's Sync API. Wormation adds the bearer token from one
Todoist credential. The personal token has account-wide access. Use a
dedicated account and verify the credential with a project read; there
is no separate connection test.

The node uses HTTP, expressions, batches and paged reads. The clock helps
generate a command ID when the caller omits it. There are no lookups or
automatic retries.

## Results

All three operations passed. Created two private projects through the
Todoist API. Kept one empty and used the other for the writes.

| Check | Observation |
|---|---|
| Create Task | Created one dated task and five batches of ten undated tasks. Each receipt contained only `id` and `commandId`. Independent reads matched all 51 IDs, task names and due dates. |
| Repeat a command | Sent the first task again with identical arguments and the same command UUID. The receipt matched the first one. A direct project read still showed exactly one task before creating the other 50. |
| Get Task | Mapped two receipt IDs into Get. Both outputs matched direct API responses in full, including a date on one task and no date on the other. |
| List Project Tasks | Passed `nextCursor` into a second List with page size 50. Pages of 50 and 1 had no overlap. With page size 20 and maximum pages 3, a single List returned the same 51 IDs. Both ended with a null cursor. |
| [Example flow](https://github.com/wormation/plugin-todoist/blob/v0.1.1/smoke.json) | Imported the tagged flow, bound the credential and supplied both project IDs. The two outputs contained an empty task list with a null cursor and 50 tasks with a continuation cursor. |

### Upgrade and restore

Saved, ran and published a v0.1.0 List node before installing v0.1.1.
The original pin still worked after installation. The upgrade review
reported `Ready`. Selected the new credential, applied the reviewed
change and ran the draft. Restored the published revision and verified
the original pin. All four runs returned one item with `tasks: []` and
`nextCursor: null`. No write was replayed during the upgrade.

### Cleanup

Rechecked project identities and privacy, confirmed there were no sections
or project comments and compared the tasks with the receipts. Deleted only
the two test projects through the API. Both deletes returned HTTP 204.
Direct GETs for both projects and all 51 tasks then returned HTTP 404.

### Failures

- Invalid token: `Todoist rejected the credential or its permissions (HTTP 401)`.
- Get a deleted task: `the Todoist task or project was not found (HTTP 404)`.
- List a deleted project: the node returned an empty page. The API also
  returned HTTP 200 with no tasks for this filter, even though a direct
  project lookup returned 404. Check the project ID separately if an
  empty list is unexpected.
- Page size 51: `select 1–50 tasks per page and 1–10 pages`.
- Due date `2026-02-31`: `use YYYY-MM-DD or an RFC 3339 due time with a UTC offset`.
  The task count remained 51.

Inspected run results, errors and worker, server and Admin UI logs contained
no token. The [tagged fixtures](https://github.com/wormation/plugin-todoist/blob/v0.1.1/parity.py#L239-L264)
cover HTTP 429. The [error handler](https://github.com/wormation/plugin-todoist/blob/v0.1.1/src/lib.rs#L231-L240)
advises waiting before retrying. Unit tests cover
[read transport failures](https://github.com/wormation/plugin-todoist/blob/v0.1.1/src/tests.rs#L156-L204)
and [lost write acknowledgements](https://github.com/wormation/plugin-todoist/blob/v0.1.1/src/tests.rs#L230-L270).
Check the project before repeating an uncertain write. Use the same command
UUID and arguments for the same logical task.

## Interface

Configured List Project Tasks in the editor and ran a flow that maps the
project ID and extracts three task names for a checklist. The screenshots
show the node configuration and the final output. Project and task IDs
have no pickers. The form leaves date formats, command UUID reuse and
cursor handling to the [guide](https://github.com/wormation/plugin-todoist/blob/v0.1.1/README.md).

## Known gaps

The node cannot edit or complete tasks. Live checks used a calendar date
and short task names. They did not exercise timestamp offsets, deliberate
throttling, outages or the 2 MiB limit per input. The release uses SDK 0.3.0.
