# Nextcloud 3.0.0

Tested the unsigned [GitHub release](https://github.com/wormation/plugin-nextcloud/releases/tag/v3.0.0)
on 2026-12-27. The single bundle matched GitHub's digest and `SHA256SUMS`:
`7f09bf5d2faa5d2b719c858ed6c3d8cc4b951d438c5bf4d985f52db63660721b`.
The component SHA-256 was
`b98981c30e6e9eeaaacee004b5e213d18de37fcbbcbc48fdc4a354972d39630c`.

The [test bench](../bench/README.md) used the published Wormation v0.71.0
server, worker and Admin UI, PostgreSQL 18 and a disposable Nextcloud 32.0.15
with Talk 22.0.20 and Deck 1.16.9. The worker trusted the bench CA. Only the
isolated test subnet was allowed. All data was synthetic.

## Requested access

| Request | Purpose |
|---|---|
| Host from the selected connection | The Nextcloud installation, including an optional base path. No preset hosts. |
| Basic or Bearer | The worker applies the app password. Basic checks the DAV root; Bearer checks the current user. The public user ID sets the DAV path. |
| HTTP, expressions and dependent choices | The API and Read nodes map inputs to the operation selected for each resource. Custom requests stay under the service URL. |
| Batch and paged reads | Read checks paths in windows and follows bounded user or group lists. |
| Binary download and envelope | Only Download needs this grant. It returns a file reference for use in the same run. |
| 14 optional API lookups and four Read lookups | Fetch identifiers or names from the selected connection, one GET per request. Each needs its own approval. |

Changes compares snapshots offline. No node automatically retries writes.
Use a dedicated account: app passwords carry the user's permissions. Provisioning
lookups can require directory access. The [route definitions](https://github.com/wormation/plugin-nextcloud/blob/v3.0.0/src/pickers.rs)
exclude share links and webhook settings. DAV discovery needs XML and other
HTTP methods, so use a list step to find collection slugs and filenames.

## Results

Uploaded the downloaded release through the Wormation API and checked the
installed component digest. Used an admin account to cover directory reads.

| Test | Result |
|---|---|
| Test connection and User → Current | Both connections succeeded and returned the expected user. |
| Read → Group → List groups | With page size 1, all pages returned three distinct groups. Offset 1 returned the second group. |
| Files | Uploaded text via the plugin, compared the bytes via WebDAV, checked that a second upload left the original intact, deleted it and confirmed absence. |
| Read | Listed seven root files. Eighteen alternating existing and missing paths produced 18 ordered results across batch windows. Exact searches found the Deck stack and Talk room. |
| Download | Both connections returned a binary reference for the sample PNG with the size of the direct download. See [size limits](#size-limits). |
| Deck and Talk | Created a card and checked the title and ID directly in the stack. Created a room and posted a message. The Talk API returned the same message ID and text. |
| [Deck work queue example](https://github.com/wormation/plugin-nextcloud/blob/v3.0.0/examples/deck-review.json) | Ran the two steps after Start with the sample board and stack. Edit Fields returned three rows with card, ID and position. Repeated in the editor. |
| Other reads | Listed calendars, address books and task lists. |
| Changes | Comparing an empty previous list with one new path emitted one creation. |

### Upgrade and restore

Installed the [2.0.0 release](nextcloud-2.0.0.md) first, saved and ran
User → Current, then installed 3.0.0. Used the upgrade review on a published
2.0.0 draft. As described in the [upgrade instructions](https://github.com/wormation/plugin-nextcloud/blob/v3.0.0/README.md#upgrading-from-2x),
set the new Basic connection and `"resource":"user"` in the target JSON.
The review returned `Ready`. The original node, patched draft and restored
revision all returned the same account. Existing expressions and destructive
operations need separate review.

### Size limits

Uploaded zero-filled files directly over WebDAV. Download returned a
67,108,864-byte binary reference at exactly 64 MiB. One extra byte failed
with “file.download: check the grant, destination and 64 MiB total limit”.
Sixteen PNG inputs produced 16 references. Seventeen failed with
“Split downloads into at most 16 files”. These checks cover file limits.
The 16 MiB aggregate API JSON limit was tested only in Rust.

## Errors

| Check | Message |
|---|---|
| Wrong app password, both connection tests | `plugin connection test returned HTTP 401` |
| Same incorrect credentials on a protected read | `user.current: HTTP 401; check the user ID and generate a new app password in Personal settings → Security` |
| Unknown file | `file.info: HTTP 404; check the path, ID and installed app` |
| Deck disabled | `deck.boards: HTTP 404; check the path, ID and installed app` |
| Existing file, overwrite off | `file.upload: HTTP 412; check whether the file already exists before enabling overwrite` |
| Bench rate limit | `user.current: HTTP 429; rate limited; wait before retrying and reduce request volume` |
| Bench outage | `user.current: HTTP 503; service unavailable; check Nextcloud and the proxy, then verify any write before retrying` |

System → Status remained public with incorrect credentials. Use the connection
test or User → Current. One read immediately after disabling Deck still
returned a board. On a second disable, a direct GET and the node both returned
404. Restored Deck and ran the example again. No app password appeared in the
checked results, errors, choices or server, worker, proxy and Nextcloud logs.
Removed the disposable installation and volumes.

## Interface

All 18 approved routes returned choices without skipped rows:

| Connection | Nextcloud | Nextcloud Read |
|---|---|---|
| Basic | Board, current stack, destination stack, card | Board ID, board title, stack title |
| Bearer | Room, attendee, Talk file recipient, user, group, assignee, new participant, user and group share recipients, notification | Room name |

Withheld and revoked lookup grants. Both times the board lookup was denied
and Deck → Cards still worked with literal IDs. In Chromium, the connection
and its edit/create buttons preceded Resource and Operation in both inspectors.
Cleared the board and stack, picked both by name, saved and reopened the draft.
Only IDs were stored for those fields. Opening and reopening made no lookup
requests. The screenshots show the four stack choices and the finished flow.

The [form tests](https://github.com/wormation/plugin-nextcloud/blob/v3.0.0/src/tests.rs)
check every guest field for help. The form explains picker credentials,
parent IDs, path formats, paging bounds, conditional writes and snapshots.

## Known gaps

- The release is unsigned. Review it before activation.
- No complete live sweep of all 77 API operations. User creation, share
  management, webhook registration and calendar or contact writes were
  outside this check. User creation can require interactive confirmation.
- Use Download for binary files. The legacy API action still depends on
  the host accepting the authenticated response as UTF-8 before Base64 encoding.
- The [automated checks](https://github.com/wormation/plugin-nextcloud/actions/runs/52146626658)
  cover the route inventory. They do not prove that every operation works
  against Nextcloud.
