# google-drive v0.2.0

[Release](https://github.com/wormation/plugin-google-drive/releases/tag/v0.2.0) · 2026-12-31 · Wormation 0.79.0 · Full test

Tester:

    Christian Münch

SHA-256: `2edc5771f0a9abdc0309df7164d66e967c8030c37fb67d70cd87c2c3ed6959d6`

## Requested access

Hosts:

    accounts.google.com
    oauth2.googleapis.com
    www.googleapis.com


Credentials:

    Google · Drive file upload


Permissions:

    binary-upload
    choices:parentId
    expressions


## Results

### tested-release

Status: done

    The published release passed the test checklist.

### least-access

Status: done

    The only node uploads files. accounts.google.com handles consent, oauth2.googleapis.com exchanges and refreshes tokens, and www.googleapis.com lists accessible folders and receives uploads. The plugin owns one Drive credential scoped to drive.file. The folder picker uses choices:parentId, binary-upload streams each input file, and expressions supply per-item values. The local test rejected folder search until the lookup was approved.

<https://github.com/wormation/plugin-google-drive/blob/v0.2.0/manifest.toml#L6-L37>

### setup-docs

Status: done

    The guide covers the minimum Wormation version, OAuth callback, Drive API, drive.file scope, three hosts, upload and folder grants, and the example flow. It explains the 5,000,000-byte file limit, 64 KiB response limit and 16 uploads per invocation. The published bundle installed on stock Wormation v0.79.0; live OAuth remains untested.

<https://github.com/wormation/plugin-google-drive/blob/v0.2.0/README.md#connect-a-test-account>

### maintainer

Status: done

    The catalog names Christian Münch as the maintainer for issues and releases of plugins in the Wormation organization, including Google Drive.

<https://github.com/wormation/plugin-catalog/blob/main/docs/maintainers.md>

### automated-tests

Status: done

    CI runs on pull requests and pushes to main. At release commit b735aeb, cargo test --locked, the standalone OAuth and host checks, and package build passed. The separate release workflow also passed its build, verification and publication jobs.

<https://github.com/wormation/plugin-google-drive/actions/runs/52820382661>

### clear-errors

Status: todo

    The simulated 401 explains how to reconnect, but 429 and 503 only report the HTTP status; users need guidance on when and how to retry safely.

### paging

Status: done

    The folder search for “team” had no match on the first simulated page. The picker passed the continuation token to the next request and returned Team files exactly once with the expected folder ID. The README also explains how to page through accessible folders.

<https://github.com/wormation/plugin-google-drive/blob/v0.2.0/parity.py#L263-L276>

### safe-upgrades

Status: todo

    The v0.1.1 migration and rollback passed with a replacement credential in a local fixture, but the saved upload was never run before and after the upgrade.

### pickers

Status: todo

    The folder picker passed simulated search and paging checks; selecting a folder with a connected Drive account and verifying the file arrives there remain untested.

### field-help

Status: todo

    Parent folder explains URLs, IDs and the root default, but the form omits the current-item requirement for Binary object ID, the source MIME type requirement and the file name limits.

### example-flow

Status: done

    The published v0.2.0 component matches the example. With simulated OAuth and Drive responses, the imported flow downloaded fixture.bin, uploaded the same bytes and mapped the returned ID to fileId in Edit Fields. The final value was receipt. No live Google file was created.

<https://github.com/wormation/plugin-google-drive/blob/v0.2.0/smoke.json>

### troubleshooting

Status: done

    The guide explains why a folder link may give no access, how to handle oversized batches, and how to avoid duplicate uploads by checking Drive after a lost or invalid reply. It gives steps to restore and republish the previous revision without replaying uploads.

<https://github.com/wormation/plugin-google-drive/blob/v0.2.0/README.md#upload-and-migration>

### screenshots

Status: todo

    Two reviewed screenshots with demo data are still needed: the configured upload node and a successful run showing the returned file ID.

### all-operations

Status: todo

    The upload passed with simulated responses; a real Drive upload, download and comparison of the stored bytes are still pending.

### current-sdk

Status: todo

    The release uses an older plugin SDK than v0.13.0.

### memory-limits

Status: done

    With the published bundle and a loopback worker, files of 4,999,999 and 5,000,000 bytes each reached the simulated endpoint once and matched the input. A 5,000,001-byte file failed before any upload. A 65,536-byte response passed and 65,537 bytes produced an explicit size error. A 17-item input failed before writing. These checks used simulated Drive responses.

<https://github.com/wormation/plugin-google-drive/blob/v0.2.0/parity.py#L287-L319>

## Test notes

    Semi-automated tested with OpenAI 6.3 Astra model.

## Known gaps

clear-errors:

    The simulated 401 explains how to reconnect, but 429 and 503 only report the HTTP status; users need guidance on when and how to retry safely.


safe-upgrades:

    The v0.1.1 migration and rollback passed with a replacement credential in a local fixture, but the saved upload was never run before and after the upgrade.


pickers:

    The folder picker passed simulated search and paging checks; selecting a folder with a connected Drive account and verifying the file arrives there remain untested.


field-help:

    Parent folder explains URLs, IDs and the root default, but the form omits the current-item requirement for Binary object ID, the source MIME type requirement and the file name limits.


screenshots:

    Two reviewed screenshots with demo data are still needed: the configured upload node and a successful run showing the returned file ID.


all-operations:

    The upload passed with simulated responses; a real Drive upload, download and comparison of the stored bytes are still pending.


current-sdk:

    The release uses an older plugin SDK than v0.13.0.


