# Capacities 2.1.0

Tested on 2026-12-25 with a dedicated space on the hosted Capacities API,
synthetic data and a fresh installation of Wormation v0.65.0 (published server,
worker and Admin UI, PostgreSQL 18). Uploaded the [GitHub release](https://github.com/wormation/plugin-capacities/releases/tag/v2.1.0)
after checking the bundle against GitHub's SHA-256:
`bf52e9e77a82a6ed306d3a55b108e3b8e02df63d36229dd7e17b5b9ef71e3a1f`.

## Requested access

- The only host is `api.capacities.io`. One bearer credential selects a
  space. Reads require `api:read`; changes also need `api:write`. There is
  no connection test. Use **Get Space** before writing.
- `capacities.api` uses HTTP to access the space, expressions and batches to
  work with input items, and dependent choices for the resource and operation.
- `browseStructure`, `lookupStructure`, `structureId` and `updateStructure`
  select object types for browsing, filtering, creating and editing. Each
  returned eight choices. For pages, `propertyId` returned eight properties
  and `collectionId` returned an empty list. `tagId` returned one choice.

## Results

| Check | Result |
|---|---|
| Space and objects | Get Space returned one space and Get Structures returned eight types. Created two pages from Markdown. Search found both and Get as Markdown returned the test text. |
| Pagination | List by Structure with Raw result and page size 1 returned `hasMore` and `nextCursor`. Using that cursor returned a different page ID. |
| Changes | Changed a title using typed properties, moved the page to trash and restored it. Independent GETs confirmed creation, the revised title, HTTP 404 in trash and the restored title. |
| Daily note and link | Appended one block to an unused date and saved a unique example.org link. Direct GETs confirmed the text and the link. |
| Example | Ran [read-object.json](https://github.com/wormation/plugin-capacities/blob/v2.1.0/docs/workflows/read-object.json) with the test credential and revised title. The final node returned the expected Markdown. |
| Upgrade | Saved and ran Get Space with v2.0.0. The pinned node still ran after installing v2.1.0. The review returned `Ready`; the upgraded draft and restored version returned the same space. |

With an invalid token the node reported “Capacities denied Space: Get Space
(HTTP 401); the token is invalid or was revoked. Create one in Capacities
under Settings → Capacities API”. A missing ID produced “Capacities Objects:
Get as Markdown found nothing (HTTP 404); check the ID and that the token
belongs to its space: The requested resource was not found.” The token did
not appear in inspected outputs, errors or server and worker logs.
[Tests](https://github.com/wormation/plugin-capacities/blob/v2.1.0/src/tests.rs)
and the [limits guide](https://github.com/wormation/plugin-capacities/blob/v2.1.0/docs/limits-and-retries.md)
cover HTTP 429 and 503. Neither was induced on the hosted service.

Cleanup removed both pages and the link (GET returned 404 for each), and
deleted the test block. Search returned zero matches. The new daily note
remained empty. Deleting the note itself returned “Capacities rejected
Objects: Delete (HTTP 400)”. A direct DELETE confirmed that Capacities
does not allow deleting it.

## Interface

Configured **Objects → Search** in the editor. The reading list kept the
title and object type for each of the three results. The seven lookups do
not include object or block IDs. Block ID has no hint about where to find it.

## Known gaps

Only a read/write test token was available. A write with read-only scope
remains unverified, as does selecting a non-empty collection. The test did
not cover every operation (including tasks), the 512 KiB response limit or
large batches.
