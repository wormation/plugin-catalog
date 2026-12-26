# Notion 0.2.0

Tested on 2026-12-26 against the Notion API with the published Wormation
v0.67.0 server, worker and Admin UI images and PostgreSQL 18 in a fresh
installation. Verified the downloaded [release](https://github.com/wormation/plugin-notion/releases/tag/v0.2.0)
against GitHub before upload. Bundle SHA-256:
`abe649db4a4c547467d6597747313db5271231d91a2aeff7fc3873680347ffb1`.

## Requested access

The single node requested only `api.notion.com` and required an HTTP
credential. Used an HTTP Bearer credential for `https://api.notion.com`
with a dedicated internal connection shared with one test parent. Get and
Search need read access. Create needs insert access. Used update access
separately to move the two new child pages to Trash after testing.

The node uses expressions for page IDs and JSON bodies, processes items in
batches and supports HTTP bodies up to 10 MiB. It requests no editor
lookups or plugin-specific credential types. The release sends
`Notion-Version: 2022-06-28`.

## Results

| Check | Observation |
|---|---|
| Create page | Mapped a parent and title with `{{ $json.data }}` in two runs. Independent API reads confirmed both child IDs, titles and parent. |
| Get page | Fetched each new child by ID and confirmed its title. |
| Search pages | Initially only one new page appeared. Once both were searchable, the direct API and the node returned the same IDs in order. With `page_size: 1`, passed `next_cursor` unchanged as `start_cursor`. Each page contained one distinct child. The second returned `has_more: false` and a null cursor. |
| Empty search | A unique query returned one output item with `results: []` and `has_more: false`, matching the API. A multiword query containing a matching word still found pages. |
| [Shipped example](https://github.com/wormation/plugin-notion/blob/v0.2.0/smoke.json) | Bound the HTTP credential and ran Get page with a child ID. Saved and reopened the draft with a downstream mapping. Both `{{ $json.id }}` in direct mode and `{{ $json.body.id }}` in full response mode returned the same ID. |
| Cleanup | Moved only the two created pages to Trash. Subsequent reads confirmed both were archived and the parent remained active. Removed the test installation. |

### Upgrade from v0.1.0

Verified the previous published bundle and saved a Get page node before
installing v0.2.0. The pinned read continued to work. Review returned
`Ready`. With `useRawData: true`, the reopened draft returned HTTP 200
and the original page ID under `body.id`. Turning the option off moved the
ID to `id`. Restoring the previous revision restored the old node pin and
the original response shape. No writes were replayed.

### Failures

- Get page with an invalid token returned `request failed with status 401`,
  `unauthorized` and `API token is invalid.` The direct API agreed.
- The connection could read the shared parent. A separate unshared page
  returned `request failed with status 404` and `object_not_found` through
  the node. The direct API also returned 404 and `object_not_found`.
  Check whether the connection can access the page before changing the ID.
- The inspected outputs and server and worker logs contained no bearer token.
- [Release tests](https://github.com/wormation/plugin-notion/blob/v0.2.0/src/lib.rs#L470-L518)
  cover lost replies, `status 429` and invalid JSON. [CI passed](https://github.com/wormation/plugin-notion/actions/runs/50565676045).
  The [guide](https://github.com/wormation/plugin-notion/blob/v0.2.0/README.md#operations)
  recommends observing `Retry-After` and checking for a created page before
  repeating an uncertain write.

## Interface

Configured Search pages in the editor and mapped the two returned titles
to workshop topics. The screenshots show the JSON query and the completed
flow. The form explains full responses. Get page has no page picker, and
Create page requires a JSON structure explained only in the guide.

## Known gaps

All three operations passed. Large batches, near-limit responses and
live throttling or outages were outside this check. The release uses
SDK 0.3.0.
