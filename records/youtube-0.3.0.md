# YouTube 0.3.0

Tested [v0.3.0](https://github.com/wormation/plugin-youtube/releases/tag/v0.3.0)
on 2026-12-29 against YouTube Data API v3. A fresh installation ran the
published Wormation v0.78.0 server, worker and Admin UI with PostgreSQL 18.
The owner authorized reads on an existing channel and limited writes to one
new private playlist and its entries. All 10 read operations and five playlist
operations passed live.

Downloaded and checked [v0.2.0](https://github.com/wormation/plugin-youtube/releases/tag/v0.2.0)
first, then v0.3.0. Uploaded each unsigned release to Wormation after
matching its bytes to the corresponding CI candidate. The
[v0.3.0 checks](https://github.com/wormation/plugin-youtube/actions/runs/52574461176)
and [release workflow](https://github.com/wormation/plugin-youtube/actions/runs/52575053601)
passed. The build used SDK 0.13.0, the current stable version on the test date.

| Artifact | SHA-256 |
|---|---|
| v0.2.0 bundle | `21e15b5a9782f8a80509563775f73f4ae56fc7c04f72ef83dee189c812075910` |
| v0.3.0 bundle | `9c00c7a05ff91dc3b50ea49012c63273ae147e1a56b3fe2cfb97811ec5c9ed11` |
| v0.3.0 component | `deffa52766810885a100332c1d4a9640ef4ca4b47afd2bc468f3d2a387bdea75` |

## Requested access

Both installations started disabled. The registered node versions and
credential types matched the tagged examples. The
[v0.3.0 manifest](https://github.com/wormation/plugin-youtube/blob/v0.3.0/manifest.toml)
requests one YouTube OAuth credential shared by the three nodes. The owner
entered the Google web client directly in Credentials for each version.
No shared credential provider was installed.

| Request | Purpose and review |
|---|---|
| `accounts.google.com` and `oauth2.googleapis.com` | Google consent, authorization code exchange and token refresh. |
| `youtube.googleapis.com` | Reads, searches, edits and the multipart upload endpoint. The worker restricts requests by method, path and selected access. |
| YouTube | **Read only** defaults to `youtube.readonly` for GET requests. **Read, edit and upload** uses `youtube.force-ssl` and allows playlist and video changes. **Upload only** uses `youtube.upload` for video insertion. Playlist edits required the second option. |
| `youtube.liked` | Expressions, HTTP, batch and paged reads support per-item filters and continuation tokens. Three optional lookups search for videos, playlists and channels. |
| `youtube.manage` | Expressions and HTTP support writes and reading current metadata before an update. Two separately approved lookups search for videos and playlists. Automatic retries are off. |
| `youtube.upload` | Maps an input file and metadata with expressions. The separate `binary-upload` permission stayed off throughout the live test. Automatic retries are off. |

## Results

| Check | Observation |
|---|---|
| [Example flow](https://github.com/wormation/plugin-youtube/blob/v0.3.0/smoke.json) | Imported the tagged file, selected the authorized credential, saved and reopened the draft. It returned one liked video and a continuation token. The next page and the first page together matched **One item per video** over two pages, in order. |
| Channels, playlists and video categories | Read the authorized channel, found two public channels by search, listed two public playlists and received 31 categories for `DE`, including assignable categories. |
| Videos | Two separate one-item pages of popular videos for `US` matched the IDs in a combined two-page read. Public search returned video IDs. Individual reads confirmed public visibility before adding two entries. |
| Create, get and update a playlist | Created one private playlist with a unique marker. Changed its title. Fresh reads confirmed the ID, owner, updated title, unchanged description and private visibility. Checked the creation receipt and marker before each subsequent change. |
| Playlist items | Added two entries and matched both entry IDs to their video IDs across two pages. Retrieved the same entry by playlist and video, then by exact entry ID. Removed that entry and verified only the second remained. |
| Cleanup | Checked the remaining entry against the receipts, deleted the test playlist by its returned ID and confirmed a new read failed with “YouTube resource not found; check the ID and channel access”. No existing playlist or video changed. Removed the disposable installation, database and local credentials. |

### Upgrade and restore

Saved, ran and published a two-page liked-video read on v0.2.0. After
installing v0.3.0 the pinned read still ran. Selected the new connection
in the upgrade review, received `Ready`, applied the proposed change and
reopened the saved draft. The upgraded read and the restored v0.2.0 read
matched the original output, including the continuation token.

### Failures

- Unknown video: “YouTube resource not found; check the ID and channel access”.
- Invalid cursor: “YouTube rejected the page token (HTTP 400); clear it or use the cursor from the same query”.
- Lookup before approval: “Check lookup approval, connection access and the installed version.”
- Checked 43 runs, 100 output rows from steps after the trigger, and the server,
  worker and Admin UI logs for common Google token, client secret and bearer
  token patterns. No matches were found.

## Interface

All five approved pickers returned 25 choices with labels and IDs for
`NASA`. The channel picker also returned a different second page. Each
picker uses a separate grant for GET `/youtube/v3/search`. Search uses
quota and can omit private content. The form explains how to map a private
resource ID, distinguish an entry from its video and select the exact
entry for duplicates. Categories have a searchable list and a custom ID
option. The forms explain access, paging, visibility, confirmation and the
upload limit.

In the editor, searched for NASA by name, selected the public channel,
saved the flow and verified the selection after reopening it. The two
screenshots show the **Artemis** search limited to five results and a
completed run. **Get a video** used `{{ $json.id }}` for each result.
**Edit Fields** kept the publication date and title. The screenshots use
a generic connection name and public NASA data.

## Size limits

Ran the installed [release tests](https://github.com/wormation/plugin-youtube/blob/v0.3.0/parity.py)
with simulated transport. Ten pages of 50 videos retained order and the
last cursor. A 512 KiB API reply and 2 MiB of projected list output passed;
one additional byte failed in each case. The [upload test](https://github.com/wormation/plugin-youtube/blob/v0.3.0/actions_test.py)
verified a 5,000,000-byte multipart transfer and rejected 5,000,001 bytes
before sending the upload.

## Known gaps

- Uploading, rating, updating and deleting videos were exercised only with
  simulated responses. These four operations need a disposable channel
  and a video created for the test.
- Empty liked-video results, authentication failures, quota limits, rate
  limiting, outages and a lost write response were covered by fixtures.
  The live review did not revoke consent, disable the API or exhaust quota.
- Public search can return HTML entities in titles. Fetch the full video
  by ID for its display title, as in the example shown in the screenshots.
