# Jira Cloud 0.1.0

Tested on 2026-12-26 against Jira Cloud with the published Wormation v0.67.1
server, worker and Admin UI images and PostgreSQL 18 in a fresh installation.
Verified the [release bundle](https://github.com/wormation/plugin-jira/releases/tag/v0.1.0)
against GitHub before upload. SHA-256:
`6afc3330e2a1c9ac00d5ec94680af86fd78e9efd59f44c515bcd265b07f580e6`.

## Requested access

The only host requested was `api.atlassian.com`. All three nodes require
the Jira Cloud connection type. The worker applies Basic authentication
using the account email and scoped API token at the gateway URL for the
site's cloud ID. The nodes use HTTP, expressions and batches. They request
no editor lookups and disable automatic retries.

The live check used only the issue connection and one dedicated synthetic
task. The [setup guide](https://github.com/wormation/plugin-jira/blob/v0.1.0/README.md#connect-a-site)
maps Test connection to `read:jira-user` and issue reads and writes to
`read:jira-work` and `write:jira-work`. Project administration requires
additional permissions. No administration credential was used.

## Results

Test connection succeeded and a direct identity check confirmed the expected
active account. Seven of the eight Jira Issues operations passed.

| Operation | Observation |
|---|---|
| Create issue | Created one Task with a synthetic summary and description. A direct API read confirmed the returned key, ID, type and content. |
| Get issue | The key, ID and summary matched the creation receipt and direct read. |
| Search issues | Restricted JQL to the exact task key, requested only the summary and set the page size to one. The result contained just that task and no continuation token. |
| List transitions | Received the transition list for the task. Its status was left unchanged. |
| Update issue | Sent a two-line description. Full response mode returned HTTP 204 with a null body. A separate read confirmed both lines. |
| Add comment | Posted one synthetic comment. A direct read of the returned comment ID confirmed its text. |
| List comments | Requested one comment at offset zero. The ID and text matched the posted comment. |

Paging evidence comes from the guide. It explains how to pass
[`nextPageToken`](https://github.com/wormation/plugin-jira/blob/v0.1.0/README.md#read-and-change-issues)
into a repeated search and how to increment
[list offsets](https://github.com/wormation/plugin-jira/blob/v0.1.0/README.md#output-limits-and-recovery).
The one-ticket scope did not exercise a second search page.

### Failures

- With the initially stored token, Test connection and a direct request to
  `GET /rest/api/3/myself` both returned HTTP 401 `Unauthorized`. Storing
  the full token and verifying its exact value on readback resolved this.
  The token and encoded authorization value were absent from inspected
  results and worker and server logs.
- A malformed issue key and a page size of 101 failed before dispatch with
  `Invalid issue identifier` and `Invalid maxResults range`.
- The [automated tests](https://github.com/wormation/plugin-jira/blob/v0.1.0/src/tests.rs#L170-L203)
  cover the shared error handler for HTTP 401, 429 with `Retry-After`, 500
  and 503. [CI passed](https://github.com/wormation/plugin-jira/actions/runs/50698523480).
  No live throttling or outage was induced.

### Example import

With only the published package installed, importing the tagged
[`smoke.json`](https://github.com/wormation/plugin-jira/blob/v0.1.0/smoke.json)
on Wormation v0.67.0 failed at `search` with `unknown node type`. Both
Jira steps reference a component whose digest starts with `a1101638`.
The installed component starts with `2ae48fc5`. The credential type also
differs. The same mismatch was present on v0.67.1.

In a temporary copy, replaced the two node types and credential type with
the installed values and limited JQL to the test key. The copy imported
and ran Search issues → Split Out → Get issue successfully. The shipped
example still needs to be exported for the published component.

## Interface

Configured Search issues in the editor. The screenshots show a mapped
issue key and a completed run with only the synthetic summary. The form
explains where to find transition IDs. It lacks ID pickers and instructions
for finding the issue type ID required to create a task.

## Known gaps

Transition issue, Jira Releases, Jira Components, insufficient scope,
multi-page reads and near-limit batches were outside the live check.
There was no earlier release to upgrade. The package uses SDK 0.3.0.
The dedicated task and comment remain in Jira. The disposable Wormation
installation was removed.
