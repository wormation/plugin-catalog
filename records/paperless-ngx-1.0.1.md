# Paperless-ngx 1.0.1

Tested on 2026-12-25 with the published Wormation v0.65.0 images (server, worker and
Admin UI) and PostgreSQL 18, in a new installation. The release was installed from
its GitHub repository through the marketplace. The bundle has the SHA-256
`90e44a57c0bf4bba93d7110c1caa9332716303fb1c08307b3522e08f69aa4a90`. Installation and
tests used the Wormation API. The flows in the screenshots ran in the editor.

The test service was Paperless-ngx 3.6.3, in a container behind an HTTPS proxy. All
accounts and data were made up for the test. The setup is in [`bench/`](../bench/).

## Requested access

| Request | Purpose |
|---|---|
| Host of the selected connection | The Paperless-ngx server, and no other host |
| Credential: API token | Signs in, recommended |
| Credential: user name and password | Alternative sign-in |

No host is preset and there are no lookups. The node only reads data.

## Results

| Test | Result |
|---|---|
| List documents, pages 1 and 2 | Succeeded, one item for each document |
| Get a document with its text | Succeeded |
| Search with hits and without hits | Succeeded, no hits give no items |
| **Full Permissions** | Succeeded |
| Connection with a token and with a password | Both succeeded |
| **Test connection** with a correct and a wrong token | Reported correctly |
| Wrong token | Failed as expected with HTTP 401 |
| Unknown document, and a page after the last one | Failed as expected with HTTP 404 |
| Service answers HTTP 429 | "rate limit exceeded (HTTP 429)" |
| Service answers HTTP 503 | "request failed (HTTP 503)" |
| Upgrade a saved node from 1.0.0 | Ready. Same output, and the restore worked |

No error message or result contained the password or token that was used.

## Interface

The form has few fields and shows only those of the chosen operation.

## Known gaps

- The node cannot upload or change documents.
- A document must be entered by ID or mapped from a list or search step.
- **Full Permissions** is not explained in the form.
- Uses plugin SDK 0.3.0. The current version is 0.6.0.
- Results and files near the documented limits were not tested.
- The release is unsigned. Wormation shows this in the review.
