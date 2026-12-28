# Discord 3.1.0

## Maintainer decision

On 2026-12-28 the maintainer approved **Silver** for this release with two
exceptions. For `tested-release`, the maintainer accepted installation,
permission review, live authentication failures and automated tests in place
of a successful live read and write. For `safe-upgrades`, the maintainer
accepted the manual migration described below. The [v2.0.0 live
results](discord-2.0.0.md) cover only that older bundle.

## Environment

Uploaded the single [published bundle](https://github.com/wormation/plugin-discord/releases/tag/v3.1.0)
to a fresh installation using the published Wormation v0.73.1 server, worker
and Admin UI images with PostgreSQL 18. The bundle SHA-256 matched GitHub:
`9a3598b01e381c13183cea9e44e59c05b8e86a48d9b0e959fd1c0ce447666221`.
All three installed nodes matched the component SHA-256 pinned in the
[example](https://github.com/wormation/plugin-discord/blob/v3.1.0/smoke.json).

## Requested access

The [manifest](https://github.com/wormation/plugin-discord/blob/v3.1.0/manifest.toml)
requests only `discord.com`, with no editor lookups or interaction grants.
All three nodes use HTTP and expressions and disable automatic retries.

- **Discord** uses the bot token for API calls and the clock for timed actions.
  The host adds the `Bot` prefix.
- **Discord Approval Link** uses the same bot credential. Execution metadata
  supplies the Admin UI origin. The node [posts one link button](https://github.com/wormation/plugin-discord/blob/v3.1.0/src/bot/approval_link.rs#L48-L75)
  per nonempty batch. Reviewers sign in to Wormation, where the following
  Approval node handles the decision.
- **Discord Webhook** uses a separate webhook URL to send batch items.
  The host requests a receipt with `wait=true`.

## Results

| Check | Observation |
|---|---|
| Invalid bot token | Test connection failed. List messages returned `Discord list: HTTP 401: authentication failed; test the Discord Bot credential and enter the raw token without the Bot prefix (code 0)`. The dummy token was absent from the inspected results and server and worker logs. |
| Approval Link without a worker origin | The node stopped with `Configure WORMATION_PUBLIC_BASE_URL with the Admin UI origin on all workers`. |
| Approval Link with the same loopback origin on server and worker | A blank title returned `Enter a title for the approval request`. A valid title with the invalid token returned HTTP 401 and advised checking the channel before retrying. |
| Webhook example | The tagged flow imported successfully. No live webhook was configured. |

[CI passed](https://github.com/wormation/plugin-discord/actions/runs/52212553392).
The [webhook tests](https://github.com/wormation/plugin-discord/blob/v3.1.0/src/webhook.rs#L57-L95)
cover the retry delay for HTTP 429 and `delivery uncertain` for HTTP 500.
The [approval fixture](https://github.com/wormation/plugin-discord/blob/v3.1.0/parity.py#L102-L141)
uses simulated Discord responses to check the button URL, preservation of
17 input items, approval and resume. Removed the disposable installation.

## Migration from v2.0.0

The previous published bundle matched its recorded digest. Wormation v0.73.1
rejected it with `retired credential type; install a newer plugin version`.
A saved v2 node could not be run or restored on this host.

Follow the [migration guide](https://github.com/wormation/plugin-discord/blob/v3.1.0/README.md#migration-and-verification).
Finish or cancel signed waits before upgrading. Replace pinned nodes and
select credentials in a draft. Replace Discord Approval Request with Discord
Approval Link followed by Approval, and Legacy send with Message → Send.
Set the public Admin UI origin on the server and every worker.

## Interface

The [Approval Link form](https://github.com/wormation/plugin-discord/blob/v3.1.0/src/schema.rs#L83-L93)
explains channel permissions, first-item templates and the following Approval
node. Channel and message IDs still require manual entry or mapping.

The two screenshots show the **Release review** draft in Wormation v0.73.1
with the published Discord v3.1.0 bundle. The first shows the review link
title and description. The second shows **Message → Send** connected only
to the **approved** output of Approval. Both use a demo bot and a sample
channel ID. The draft was never executed or published.

## Known gaps

No successful authenticated read, write, webhook delivery or approval handoff
was verified against live Discord. The [paging instructions](https://github.com/wormation/plugin-discord/blob/v3.1.0/README.md#messaging-and-outputs)
describe grouped results and cursors. Live pagination, throttling, outages,
large batches and near-limit uploads remain untested. A full editor review
and a screenshot of a completed live run are outstanding.
