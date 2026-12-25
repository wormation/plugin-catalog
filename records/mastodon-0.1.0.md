# Mastodon 0.1.0

Tested on 2026-12-25 in a fresh installation of the published Wormation v0.65.0
server, worker and Admin UI images with PostgreSQL 18. Downloaded the
[release](https://github.com/wormation/plugin-mastodon/releases/tag/v0.1.0)
and uploaded it through the Wormation API. The bundle matched GitHub's SHA-256:
`da0f5e628ffdb551f1ff7634a54bf9c170a6f6ec8c947e8e69e568a07b5b345d`.

The [bench](../bench/README.md#mastodon) ran Mastodon 5.0.4 with PostgreSQL 18
and Redis 7 on an internal network without federation. The stock worker trusted
the HTTPS proxy's CA. A tenant network rule allowed the bench subnet.
`tootctl` created two confirmed accounts. All posts were synthetic.

## Requested access

| Request | Purpose |
|---|---|
| Host from the connection, no preset hosts | Send requests to the selected Mastodon instance |
| Mastodon account | Supply the user token as a bearer credential to both nodes |
| HTTP, expressions and batches | Read or publish on the instance, mapping fields for each input item |

Both tokens had `read:accounts` for **Test connection** and account lookup.
The reader also had `read:statuses` and the publisher had `write:statuses`.
There are no picker requests. **Look up account** is a read operation.

## Results

| Test | Result |
|---|---|
| Test connection | Both users passed `verify_credentials`. A wrong token returned “plugin connection test returned HTTP 401”. |
| Look up account → List account statuses | With **Limit** 40, passing the last ID as **Max ID** returned 40, then 5, then 0 items. All 45 IDs matched the database in descending order. |
| Get status | The newest status matched the first item on the first page. |
| [Shipped smoke.json](https://github.com/wormation/plugin-mastodon/blob/v0.1.0/smoke.json) | Imported the flow, selected the reader on both nodes and changed the example handle to the local reader. The saved flow returned the expected 20 newest IDs. |
| Create status | Published three posts with a content warning. The text, warning and visibility in PostgreSQL matched Public, Unlisted and Followers only. The other user could fetch the first two and got HTTP 404 for the third. |
| Repeat the same post with the same idempotency key | Both runs returned the same ID. Only one row had that text. |
| Reply to the reader's post | A direct Mastodon API read confirmed `in_reply_to_id` matched the parent. |
| List 40 statuses for each of 16 input items | All 640 IDs matched across two processing windows and two pages of run data. |

### Failures

The table quotes the messages after the node, item and operation prefix. For
HTTP 429 and 503 the bench proxy supplied the responses. The other HTTP errors
came from Mastodon.

| Test | Message |
|---|---|
| Wrong token on a public account lookup | “HTTP 401. Check the saved user token.” |
| Publish with the reader | “HTTP 403. Check token scopes and account permissions.” |
| Unknown account or status ID | “HTTP 404. Resource unknown to this instance or inaccessible.” |
| Publish 501 characters | “HTTP 422. Check the fields and instance posting limits.” |
| Rate limit on lookup and publishing | “HTTP 429. Rate limited. Wait before trying again.” |
| Outage on lookup | “HTTP 503. Check the connection and response.” |
| Outage on publishing | “HTTP 503. The post may exist. Check the Mastodon account before rerunning.” |
| List 41 statuses per page | “Limit must be an integer from 1 to 40.” |
| Send 1,025 inputs | “invalid config: batch requires at most 1024 items on the main input only; split larger batches” |

Direct POST requests confirmed both rejected writes: HTTP 403, “This action
is outside the authorized scopes”, and HTTP 422, “Validation failed: Text
character limit of 500 exceeded”. Neither created a post.

Neither user token appeared in the inspected results, error messages or
container logs. Both tokens returned HTTP 401 after revocation. The bench and
its data were removed.

## Interface

Built and ran **Riverside Coffee updates** in the editor with Playwright.
The screenshots show **Create status** and the successful run. **Edit Fields**
keeps the author, status ID, visibility and warning.

The form explains the account handle format, **Max ID**, one post per item,
reply visibility and how long Mastodon remembers an idempotency key. The limit
label shows the range. ID fields default to `{{ $json.id }}`.

## Known gaps

- **Large batches:** Set **List account statuses** to the same reader account
  ID and limit 40, then send 200 empty objects to the node. The stock worker
  stopped with “wasm trap: all fuel consumed by WebAssembly”. Mastodon logged
  no HTTP 429. Use smaller batches. The test did not establish the 16 MiB
  output limit or the 2 MiB response limit.
- Account and status IDs must be mapped or entered by hand.
- This first release has no earlier version to upgrade from. It is unsigned
  and uses plugin SDK 0.4.0. The current SDK was 0.6.0.
- Remote accounts, federation and rate limiting by a live instance were not tested.
