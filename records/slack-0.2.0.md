# Slack 0.2.0

Tested both operations of `slack.messages` on 2026-12-25 against a dedicated
Slack workspace. Used the published Wormation v0.66.0 server, worker and
Admin UI with PostgreSQL 18. Downloaded the
[v0.2.0 bundle](https://github.com/wormation/plugin-slack/releases/tag/v0.2.0)
and compared its SHA-256 with GitHub before upload:
`7fac70d43500e23469a41a72ef845c115235f83edc90de6b68c5abce72dc8d62`.

## Requested access

- Approved only `slack.com`. The node uses a generic HTTP Bearer credential
  for `https://slack.com`. The worker authenticates `conversations.list` and
  `chat.postMessage`. There are no editor lookups or other requested hosts.
- The bot needed `channels:read` to list public channels and `chat:write`
  to post in a joined channel. The test also granted `channels:history` to
  check delivery independently. The node has no history operation.
- Batch and expression support let the node build a request for each item.
  The 10 MiB HTTP allowance covers message and channel responses.

## Results

| Check | Observation |
|---|---|
| List channels | With `limit=1`, passing each `response_metadata.next_cursor` into the next request produced three distinct public channels across three pages. The final cursor was empty. The IDs matched a direct Slack request. |
| [Example flow](https://github.com/wormation/plugin-slack/blob/v0.2.0/smoke.json) | With the bot credential bound, the final step returned `ok: true`, one channel matching Slack's first result and a nonempty cursor. |
| Send message | After the two test channels were made public, confirmed the bot belonged to one of them. A literal JSON payload and a second payload with channel and text mapped from a preceding Set node each returned `ok: true` and a timestamp. |
| Delivery and cleanup | `conversations.history` confirmed both texts, the bot author and both receipt timestamps. Deleted those two posts with `chat.delete`. A second history read confirmed both were gone. |
| Invalid credential | List channels returned `ok: false` and `error: invalid_auth` with a dummy token. Slack returned HTTP 200 for the same request directly. |
| Unknown channel | Send message returned `ok: false` and `error: channel_not_found`. The direct request agreed. |
| Bot outside the channel | Send message returned `ok: false` and `error: not_in_channel` for the other test channel. The direct request agreed. |

Slack can report an application error in a successful HTTP response. All
three negative runs completed with a result item. Check `ok` before reading
`ts` or passing the result to the next action. The credential was absent
from the inspected outputs, errors and worker and server logs.

Saved and ran List channels with the published v0.1.0 bundle, then reran the
pinned node after installing v0.2.0. Following the
[migration guide](https://github.com/wormation/plugin-slack/blob/v0.2.0/README.md#breaking-changes-and-migration-from-010),
enabled **Raw data (full response)** to keep the previous `body` mapping.
Review returned `Ready`. The upgraded and restored drafts returned the
same first channel ID. The v0.2.0 default exposes `ok` and `channels` directly.

For rate limits and connection failures, the
[release tests](https://github.com/wormation/plugin-slack/blob/v0.2.0/src/lib.rs#L499-L576)
simulate HTTP 429 and a lost acknowledgement. They check that the error
identifies the affected item and a failed send is not replayed by default.
[CI passed](https://github.com/wormation/plugin-slack/actions/runs/50565679333).
The [guide](https://github.com/wormation/plugin-slack/blob/v0.2.0/README.md#use-slackmessages)
explains how to check for delivery before retrying an uncertain send.

## Interface

Selected the HTTP credential and List channels in the editor. The screenshots
show a public-channel query with a page size of two and a completed flow that
reports success and whether another page is available. The form lacks a
channel picker, a JSON payload example and instructions for cursor paging.

## Known gaps

- The sign-in check used an invalid token. Actual revocation was not tested.
- The node requires `https://slack.com`, so the bench's alternate 429 and
  503 hosts were unavailable. No live throttling or service outage was induced.
- Private channel access, large batches and responses near 10 MiB remain
  unverified. The release uses SDK 0.3.0.
