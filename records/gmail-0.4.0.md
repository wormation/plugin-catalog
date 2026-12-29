# Gmail 0.4.0

Tested [v0.4.0](https://github.com/wormation/plugin-gmail/releases/tag/v0.4.0)
on 2026-12-29 with a dedicated Gmail mailbox. A fresh installation ran the
published Wormation v0.79.0 server, worker and Admin UI with PostgreSQL 18.7.
The worker advertised `host:plugin-oauth-permissions-v5`. The owner authorized
two credentials for the same mailbox: **Read only** and **Send only**.

Installed through **Marketplace → Open repository**. The download,
[CI artifact](https://github.com/wormation/plugin-gmail/actions/runs/52596609622),
Marketplace preview and installed origin agreed on the bundle digest. The
[release workflow](https://github.com/wormation/plugin-gmail/actions/runs/52596954128)
passed. GitHub verified the signed tag. The bundle is unsigned. The plugin
uses [SDK 0.13.0](https://github.com/wormation/plugin-sdk/releases/tag/v0.13.0),
the current stable release on the test date.

| Artifact | SHA-256 |
|---|---|
| v0.4.0 bundle | `f0b27fa2a87cf0ec2d203f8967511eabccdad0870583957a9057e075469ec57d` |
| v0.4.0 component | `cb32f256ef80a4b4b651ac02c47c08ce425fd846fdcb68c0d402f9c3d924a355` |
| v0.2.0 bundle for the isolated upgrade | `81aa5a970501cd3f1ceab394a1ccdd94791e14ea5ef485ef30c975001d7872fa` |

## Requested access

The [manifest](https://github.com/wormation/plugin-gmail/blob/v0.4.0/manifest.toml)
and the installation requested the same three hosts. Gmail started disabled
and needed no shared provider. Approved only those hosts, the ordinary Gmail
credential and its four searches.

| Request | Purpose and review |
|---|---|
| `accounts.google.com` and `oauth2.googleapis.com` | Google consent, authorization code exchange and token refresh. |
| `gmail.googleapis.com` | Fixed API origin for mail operations and GET lookups under `/gmail/v1/users/me/`. The selected permission limits methods and paths. |
| Gmail | Defaults to `gmail.readonly`. `gmail.send` permits sending. Replies need both scopes. `gmail.drafts` covers draft management and `gmail.modify` permits mailbox changes. Only the two individual read and send scopes were used live. |
| `gmail.messages` | HTTP, batches and expressions support one request per input for ordinary reads and sends. Dependent choices filter operations by resource. Larger HTTP bodies support MIME. Execution metadata supplies the trusted review link. The alternative HTTP credential stayed disabled. |
| Searches | Each of `labels`, `messages`, `drafts` and `threads` needs a separate lookup approval. A user can also map IDs directly. |
| `gmail.delete` | The separate credential requests `gmail.messages.delete` for permanent message or thread removal. Searching for IDs adds `gmail.messages.readonly`. The credential and both searches stayed disabled. |
| `gmail.messageReceived` | The callback trigger takes IDs from a private Apps Script. Its events are unsigned. Fetch the message with an authorized credential before acting. The callback grant stayed disabled. |

## Results

Seven actions passed against Gmail: **Get many** and **Get** for each of
messages, drafts and threads, plus **Send message**.

| Check | Observation |
|---|---|
| Draft | The owner saved one unsent test draft. The picker and list agreed on the draft ID and nested message ID. Mapped the draft ID to Get draft. Confirmed the single recipient and checked Gmail's `from:me` and `to:me` filters before sending. |
| Send and receive | Sent two distinct plain-text test invoices to the same test mailbox. A fresh Inbox read with the other connection matched each receipt, thread ID, recipient, subject and decoded body. |
| Paging | With combined output and page size one, mapped `{{ $json.nextPageToken }}` into the same search. The first two pages matched both receipts in the same order as individual output. Gmail supplied another token. The third page was empty and had no token. A search with no matches produced zero individual items. |
| Threads | Listed the two conversations and mapped their IDs to Get thread. Both contained the expected message IDs. |
| [Example flow](https://github.com/wormation/plugin-gmail/blob/v0.4.0/smoke.json) | Imported the tagged file, checked the component and read-only credential binding, saved and reopened the draft. The run returned one combined page with one message reference and a continuation token. |

### Failures and cleanup

- Unknown message: “Gmail could not find this item (404). Verify the ID and mailbox.”
- Send with **Read only**: “request outside approved OAuth routes”. The
  worker rejected the request before sending. The test search remained empty.
- All four lookups with **Send only**: “Choose a credential with read access
  or enter the ID manually.”
- The owner confirmed removal of the two messages and draft and reported
  revoking the Google grant. The single list request immediately afterward
  succeeded with an empty page. When the grant stopped working remains unknown.
- Checked 67 run records, 87 output items after Start and the server, worker
  and Admin UI logs for common OAuth token, bearer token and client secret
  patterns. No matches were found. Removed the disposable installation,
  database and local credentials.

### Upgrade and restore

The previous Gmail release requested six hosts. It stayed off the live
bench. The maintainer approved a separate
[read-only upgrade test](https://github.com/wormation/plugin-gmail/blob/v0.4.0/parity.py)
with the published bundles, simulated Google responses, a loopback worker
and only the three hosts above.

Saved, ran and published a List node on Wormation v0.76.0 with Google
provider v0.1.0 and Gmail v0.2.0. The pinned read still ran after the host
upgrade and v0.4.0 installation. Upgrade review returned `Ready` with the
new read-only credential. Applying the patch retained the query expressions,
repeated labels, page size and cursor. The reopened draft kept its original
publication. The upgraded draft, new publication and restored v0.2.0 flow
returned the original result. All six GETs matched. Restoration recovered
the original credential binding.

## Interface

The four live searches returned the Inbox label, both message IDs with
thread IDs, the test draft with its nested message ID and both conversations
with snippets. The form explains the two draft IDs, label changes across
a thread, paging, output modes, reply access, review links and irreversible
deletion. The credential appears before Resource and Operation.

In Chromium, built a [message search](../images/gmail/a26188a9122f4e92f044e21e60666d8fb6283588be9df8038ba758cf3bed26c9.webp)
for `from:me to:me subject:invoice`, selected Inbox by name, saved the draft
and verified the stored ID on reopening. **Get message** used `{{ $json.id }}`
for each result. **Edit Fields** kept only the snippet as `summary`. The
[completed run](../images/gmail/21172fecb36c92e640217ce2248ef6d6fb415bbf5bcd8d6e0b6500c711e385b3.webp)
shows both synthetic invoice summaries.

## Size limits

The installed [release tests](https://github.com/wormation/plugin-gmail/blob/v0.4.0/parity.py)
used simulated responses. A 10 MiB padded JSON response passed in direct
and raw modes. One additional byte failed. Exceeding 100,000 items stopped
execution before request 17. The [Rust tests](https://github.com/wormation/plugin-gmail/blob/v0.4.0/src/lib.rs#L852-L897)
also filled the 16 MiB serialized output budget across batch windows and
verified that the next item failed.

## Known gaps

- The [installed action tests](https://github.com/wormation/plugin-gmail/blob/v0.4.0/actions_test.py)
  used simulated transport for replies, approvals, draft changes, labels,
  read state, Trash, permanent deletion and incoming callbacks. These 17
  actions and the trigger still need live coverage.
- Only the simulated tests verified denial after a rejected token refresh,
  rate limits, outages and lost write acknowledgements.
- Gmail highlighted a matching word with `<b>` tags in a thread search
  snippet. Treat snippets as untrusted text. The message reads in the
  example shown here returned plain snippets.
