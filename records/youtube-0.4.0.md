# YouTube 0.4.0

Tested [v0.4.0](https://github.com/wormation/plugin-youtube/releases/tag/v0.4.0)
on 2026-12-29 against YouTube Data API v3. All ten reads and five playlist
operations passed on an authorized test channel. **List liked videos**
returned one row per video by default. Flows that use `nextPageToken`
can keep the previous output by turning off **One item per video**.

The disposable installation ran the published Wormation v0.79.0 server,
worker and Admin UI with PostgreSQL 18.7. Uploaded the verified GitHub
release files in order, starting with v0.3.0. The v0.4.0 download matched
the [CI candidate](https://github.com/wormation/plugin-youtube/actions/runs/52600105995)
byte for byte. Marketplace preview reported the same bundle digest.
The [release workflow](https://github.com/wormation/plugin-youtube/actions/runs/52600765470)
passed with [SDK v0.13.0](https://github.com/wormation/plugin-sdk/releases/tag/v0.13.0),
the current stable SDK on the test date. Both bundles are unsigned.

| Artifact | SHA-256 |
|---|---|
| [v0.3.0 bundle](https://github.com/wormation/plugin-youtube/releases/tag/v0.3.0) | `9c00c7a05ff91dc3b50ea49012c63273ae147e1a56b3fe2cfb97811ec5c9ed11` |
| v0.4.0 bundle | `0ace860c57b135f91e5939b949e7160fc22d4338117b4f13379808d217b1dada` |
| Installed v0.4.0 component | `d807ea5417c5ed66686b108bf34ab6638d8c7eb9d2a163ac8dfb56bbccf6e1a8` |

## Requested access

Both installations started disabled with no grants. The component digests
matched the downloads, and the node and credential types matched the tagged
examples. Only the version changed in the [manifest](https://github.com/wormation/plugin-youtube/blob/v0.4.0/manifest.toml).
The three nodes share one YouTube OAuth credential type and require no
separate provider.

| Request | Purpose and review |
|---|---|
| `accounts.google.com`, `oauth2.googleapis.com` | Google consent, authorization code exchange and token refresh. |
| `youtube.googleapis.com` | YouTube Data API calls. The worker restricts the HTTP methods and paths for each access level. |
| YouTube | **Read only** defaults to `youtube.readonly` for GET requests. Playlist edits required **Read, edit and upload** (`youtube.force-ssl`). **Upload only** (`youtube.upload`) permits video insertion. |
| `youtube.liked` | HTTP, expressions, batches and paging support reads. Separate grants allow video, playlist and channel searches. |
| `youtube.manage` | HTTP and expressions support writes and reading current metadata before updates. Video and playlist searches each require approval. Automatic retries are off. |
| `youtube.upload` | Expressions map the input file and metadata. The separate `binary-upload` grant stayed off throughout the live review. Automatic retries are off. |

## Results

| Live check | Observation |
|---|---|
| [Example flow](https://github.com/wormation/plugin-youtube/blob/v0.4.0/smoke.json) | Imported the tagged flow, selected the connection, saved and reopened the draft. It returned two rows. Each had `id`, `title`, `description`, `channelId`, `channelTitle`, `publishedAt` and `duration` at the top level. |
| Pagination and mapping | The rows matched the `videos` array in combined mode and two one-video pages fetched with the cursor, in order. With two inputs, **Edit Fields** mapped `{{ $json.id }}` on four rows and linked each to the correct input. |
| Videos | Two separate one-item pages of popular videos for `US` matched the IDs in a two-page read. A public search passed five IDs to **Get a video**. Each result belonged to NASA and had public visibility. |
| Channels, playlists and categories | Read the authorized channel, found two public channels by name, listed two public playlists and received 31 categories for `DE`, including assignable categories. |
| Create, read and update a playlist | Created one private playlist with a unique marker. Before each subsequent change, checked its ID, owner, privacy, marker and entries against the receipts. A fresh read confirmed the new title and unchanged description and visibility. |
| Playlist items | Added two public videos. Listing one entry per page returned both entry IDs and their matching video IDs. Retrieved the same entry by playlist and video, then by exact entry ID. Removed that entry and verified only the other remained. |
| Cleanup | Deleted the test playlist by its returned ID. A new read confirmed its absence. Existing playlists and videos stayed unchanged. Removed the disposable installation, volumes and local credentials. |

### Upgrade and restore

Saved, published and ran a v0.3.0 node with page size 1 and two pages.
It returned one item containing two videos and a cursor. The pinned node
returned the same item after installing v0.4.0. Approved reuse of the
compatible connection through Wormation's credential review.

The [draft upgrade](https://github.com/wormation/plugin-youtube/blob/v0.4.0/README.md#upgrade-and-rollback)
with `splitLiked: false` reported `Ready`. Applied the change, saved and
reopened the draft. Its videos and cursor matched v0.3.0 exactly. Omitting
`splitLiked` returned the same two videos as separate rows in order.
Restoring the published v0.3.0 revision restored both the node and its
original output.

### Failures

- Unknown video and deleted test playlist: “YouTube resource not found; check the ID and channel access”.
- Invalid cursor: “YouTube rejected the page token (HTTP 400); clear it or use the cursor from the same query”.
- Lookup before approval: “Check lookup approval, connection access and the installed version.”
- Unconnected credential in a separate stock installation: “authorize this credential before using it”.

The [installed tests](https://github.com/wormation/plugin-youtube/blob/v0.4.0/parity.py)
simulated an expired grant (401), quota exhaustion (403), rate limiting
(429) and an outage (503). The errors directed users to reconnect, check
quota, wait before retrying or check service availability, respectively.

Checked 48 YouTube runs, 119 output rows after the trigger and the server,
worker and Admin UI logs for common OAuth token, bearer token and Google
client secret patterns. Found no matches.

## Interface

In the sidebar and expanded editor, the connection came before **Resource**
in both display and keyboard order. A new node selected **List liked videos**
with **One item per video** on. Saving retained that setting. Switching to
**Get many videos** showed **One item per result** instead.

All five approved pickers returned 25 labeled IDs for `NASA` through
`GET /youtube/v3/search`. The channel picker returned a different second
page. Selected NASA by name in the editor and confirmed its ID after
reopening the flow. The [forms](https://github.com/wormation/plugin-youtube/blob/v0.4.0/src/form.rs)
explain search quota, private IDs, duplicate playlist entries, pagination,
visibility, deletion confirmation and file limits. Categories support a
searchable list and a custom ID.

- [Liked video settings](../images/youtube/f9aa67bb326b30b9a1f376f3d962454c11efe7dc7b33973c166bc07abcdcbd9f.webp) show the default switch and mapping help without account results.
- [Completed public search](../images/youtube/e4a11d3ca0a57c19acc3662df7a686db8ed0995e411bfee68dd6c228ad086fef.webp) shows **Edit Fields** keeping the publication date and title for five NASA videos about the Webb telescope.

## Size limits

With simulated HTTP responses, the installed release kept 500 videos in
order across ten pages and retained the last cursor in combined mode.
A 512 KiB API reply and 2 MiB of projected list output passed. One extra
byte failed in each case. The [upload checks](https://github.com/wormation/plugin-youtube/blob/v0.4.0/actions_test.py)
accepted 5,000,000 bytes and rejected 5,000,001 before transfer.

## Known gaps

- Uploading, rating, updating and deleting videos passed only with simulated
  responses. Live verification needs a disposable channel and test video.
- The tests used fixtures for empty liked-video results, a lost write
  response, expired consent, quota exhaustion, rate limiting and outages.
