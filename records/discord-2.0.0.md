# Discord 2.0.0

Tested on 2026-12-26 with the published Wormation v0.66.0 server, worker and
Admin UI images and PostgreSQL 18. Used two designated Discord channels for
synthetic messages and permission checks. Compared the downloaded
[v2.0.0 bundle](https://github.com/wormation/plugin-discord/releases/tag/v2.0.0)
with GitHub before upload. SHA-256:
`6bdb7e784bbda768e8864734b5c817e669d1a6b61db201088cd73cdf2a505750`.

## Requested access

The only requested host was `discord.com`. Each node ran with just its own
credential type approved. No editor lookups were requested. All three nodes
support expressions and disable automatic retries.

- **Discord** uses the Discord Bot token for HTTP requests. The host adds
  the `Bot` prefix. The clock supports time-based operations. Interactive
  waits request `signed-response`. Ordinary message operations ran with
  that grant disabled. See the upgrade exception below.
- **Discord Webhook** uses a webhook URL for batched HTTP sends. The host
  requests a receipt with `wait=true`. The attachment was downloaded
  separately for comparison.
- **Discord Approval Request** uses the separate Discord Approval Bot
  credential and the `approval` grant. The host binds the buttons to a
  downstream Approval node. A linked reviewer and a public HTTPS callback
  for the application are required.

## Results

| Check | Observation |
|---|---|
| Test connection | Both releases authenticated the bot. Before channel access was configured, Get channel and a direct request both returned HTTP 403 (50001). Authentication alone does not establish access to a channel. |
| Send, Edit own message, Get | Sent a message without push notifications, edited its text and fetched it by ID. Independent Discord reads confirmed the original and updated content. |
| Get Many | Read two one-item pages using `before` and `nextBefore` with `splitResults: false`. With splitting enabled, a two-item request produced the same two test message IDs in order. |
| Create poll | A direct read confirmed the question and both choices. |
| Delete | Deleted three bot messages and the poll. Each subsequent Discord read returned 404 (10008). |
| [Webhook example](https://github.com/wormation/plugin-discord/blob/v2.0.0/smoke.json) | Bound the shipped flow to the dedicated webhook. Confirmed the message ID, destination, text and absence of mentions directly. |
| Webhook attachment | Sent a text file and checked the receipt and generated message link. The downloaded file matched all 36 bytes. Both webhook messages were deleted (204) and subsequent reads returned 404 (10008). |
| Interactive approval | Sent a notification with Approve and Reject buttons to the test channel. The notification preserved the input item. The linked reviewer approved in Discord. Wormation recorded `APPROVAL_STATUS_APPROVED` on the intended node, attributed the decision to that reviewer and completed the run successfully. |

The callback gateway forwarded only `POST /discord/interactions` to the
isolated test server. An unsigned POST returned 401. GET on that path and
the other paths checked returned 404. After the approval, deleted the
notification and verified 404 (10008), revoked the reviewer link and closed
the tunnel. Inspected results and worker and server logs contained neither
the bot token nor the webhook secret.

### Upgrade from v1.1.1

Verified the previous published bundle and saved a grouped message read.
The pinned node continued to run after installing v2.0.0. Following the
[migration guide](https://github.com/wormation/plugin-discord/blob/v2.0.0/README.md#migration-and-verification),
selected the new credential and set `splitResults: false`. Review initially
blocked this read with `Approve signed-response in Manage capabilities`.
Enabling that grant for v2.0.0 on the isolated installation changed the
review to `Ready`. The reopened draft and restored version both returned
the original message ID and cursor. Disabled the grant again.

### Failures

- Invalid bot token: Test connection failed. List messages reported
  `Discord list: HTTP 401: authentication failed; test the Discord Bot credential and enter the raw token without the Bot prefix (code 0)`.
- With View Channel allowed and Send Messages denied, the node reported
  `Discord send: HTTP 403: missing permission; check channel overrides, bot role hierarchy and operation permissions (code 50013)`.
  The direct request also returned 403 (50013). Neither posted a message.
- For rate limits and outages, the
  [release tests](https://github.com/wormation/plugin-discord/blob/v2.0.0/src/webhook.rs#L77-L91)
  cover the retry delay for HTTP 429 and `delivery uncertain` for HTTP 500.
  [CI passed](https://github.com/wormation/plugin-discord/actions/runs/50565678891).
  Check the channel before retrying an uncertain send.

## Interface

In the editor, selected Message → Get Many and mapped the channel and
pagination boundary from a previous step. The screenshots show the node
and a completed flow that keeps only the two synthetic message texts.
The bot form explains copying IDs and splitting lists. It lacks live ID
pickers, and the approval form needs help locating the Approval node ID.

## Known gaps

The live checks stayed within the two designated channels. Threads,
server and role changes, invites, moderation, direct messages, signed waits,
other bot operations and the rejection branch remain unverified. No live
throttling or outage was induced. Large batches and near-limit attachments
were outside the check. The release uses SDK 0.3.0.
