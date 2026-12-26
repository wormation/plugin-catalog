# Bluesky 0.1.0

Tested against Bluesky on 2026-12-26 using the published Wormation v0.68.0
server, worker and Admin UI images with PostgreSQL 18. Verified the
[release bundle](https://github.com/wormation/plugin-bluesky/releases/tag/v0.1.0)
against GitHub before upload. SHA-256:
`cfaba7c41e2a8a7b38de436acbeca208a3a130f2d59f6d54c06ee17938218e1c`.

## Requested access

Bluesky Public uses `public.api.bsky.app` for anonymous reads. Tested it
with only this host approved on v0.65.0. Bluesky Publish uses `bsky.social`
for the session check and record creation. Only Publish requires the
Bluesky access token. Both nodes use HTTP, batches and expressions.
Publish uses the clock for post timestamps and disables automatic retries.
Neither node requests lookups.

Use the short-lived `accessJwt` from an external session. The node does
not renew it. For scheduled publishing, arrange renewal outside Wormation.
The [guide](https://github.com/wormation/plugin-bluesky/blob/v0.1.0/README.md#publish-a-post-or-reply)
explains token handling and how to check for a post after an uncertain write.

## Results

All four operations passed on v0.68.0. Test connection succeeded with the
dedicated test account. The session handle and decentralized identifier
(DID) matched the public profile.

| Check | Observation |
|---|---|
| Get profile | Looked up `bsky.app` by handle and used the returned DID to retrieve the same handle. |
| Get author feed | Passed the first page's cursor to a second request for the same actor. Two pages of three posts yielded six distinct post URIs. |
| [Example flow](https://github.com/wormation/plugin-bluesky/blob/v0.1.0/smoke.json) | Imported the tagged flow unchanged. Get profile → Get author feed → Split Out returned 25 items with post URIs. |
| Create post | Published one labeled test post with mapped text. A direct repository read confirmed the text, URI and content identifier (CID) from the receipt. |
| Reply | Mapped the post receipt into the first reply. Its parent and root both matched the original post. A nested reply used the first reply as parent and the original as root. Independent reads matched the text and both URI/CID pairs for each reply. |

### Cleanup

The test account started with no posts. The repository contained exactly
the three expected records after publishing. Deleted them in reverse
order through the repository API, matching the recorded URI, text and CID
before each deletion. A list returned zero posts. One immediate follow-up
read returned HTTP 500. A fresh check returned `RecordNotFound` for all
three keys, and the public `getPosts` query for those URIs returned an
empty list. No write was replayed.

### Failures

- With a dummy token, Test connection failed and Publish stopped at
  `com.atproto.server.getSession: HTTP 400 InvalidToken. Renew the saved Bluesky access token.`
  A direct session check confirmed 400 `InvalidToken`.
- With the valid session, the node rejected a 301-character ASCII string
  with `Enter nonblank text up to 300 graphemes and 3,000 UTF-8 bytes`.
  The account still had zero posts before the thread test.
- An unknown handle on v0.65.0 returned `HTTP 400 InvalidRequest. Check the request fields.`
- [Release tests](https://github.com/wormation/plugin-bluesky/blob/v0.1.0/src/tests.rs#L268-L304)
  cover denied access, throttling, HTTP 503 and lost acknowledgements.
  The [session fixture](https://github.com/wormation/plugin-bluesky/blob/v0.1.0/parity.py#L360-L374)
  checks that an expired token prevents the write request.
  [Release commit CI passed](https://github.com/wormation/plugin-bluesky/actions/runs/51565151452).

Inspected results, errors and server, worker and Admin UI logs contained
no access token. Removed the disposable installations.

## Interface

Configured Get author feed in the editor and mapped the actor from Get
profile. The screenshots show the three-post limit and the completed
summary with the handle, page size and availability of the next page.
The reply form defaults to the preceding receipt. It lacks pickers and
instructions for finding the parent references.

## Known gaps

The live negative check used an invalid token. Natural expiry, deliberate
throttling, outages and near-limit batches were outside the live check.
There is no previous release to upgrade. The package uses SDK 0.4.0.
