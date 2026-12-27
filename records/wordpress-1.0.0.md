# WordPress 1.0.0

Tested on 2026-12-27 with a fresh installation of the published Wormation
v0.71.0 server, worker and Admin UI, PostgreSQL 18 and WordPress 7.2 in
DDEV. The [GitHub release](https://github.com/wormation/plugin-wordpress/releases/tag/v1.0.0)
contained one bundle. Its SHA-256 matched GitHub and the verified CI build:
`d843f061acae0fc82cb2f874ed3da7dd028f1cde4d52ef925b7cd25d6b363bb9`.
Uploaded the bundle through the Wormation API and checked the installed
component SHA-256:
`3ec335e0c842490ccb7bdd0ecc4c4e64d7d52660257c0bd86d679b43ca72cab9`.
The release uses SDK 0.10.0, the current stable version on the test date.

The disposable site used pretty permalinks, synthetic data and separate
administrator and contributor application passwords. The worker trusted
the local CA and the tenant allowed the private test network. For the file
checks only, the HTTP Request node could also read from that network.
TLS verification stayed enabled.

## Requested access

- Both nodes use the selected connection's HTTPS site. No host is preset.
  Nonstandard ports need a separate host and port grant. Both authentication
  types use `GET /wp-json/wp/v2/users/me` for **Test connection**.
- Content uses HTTP, expressions, batches and pagination for the REST calls.
  Random values supply new user passwords. The resource selector limits
  the operation choices. Each of the eight optional ID lookups grants a
  read of its corresponding collection.
- Upload Media uses expressions and the `binary-upload` and
  `binary-upload-form-data` grants for one multipart file per input.
  Neither node requests automatic retries.

## Results

All 17 content operations and the separate upload passed. Checked changes
independently with WP-CLI.

| Resource | Operations and observed result |
|---|---|
| Posts | Created a draft with an author, category, tag and featured image. Verified the draft and attachment ID. Updated the title and published. Get and a modified-after list returned the same post with the expected editorial metadata. |
| Pages | Created a draft, verified its status, renamed and published it. Get returned the published page and search found its ID. |
| Users | Created a subscriber and updated the role to author. Verified both roles. Get and search returned the updated name. No password appeared in the results. |
| Categories and tags | Separate searches returned the IDs used for the post. |
| Media | Uploaded a PNG, checked its stored size and SHA-256, updated its title, caption and alt text, then retrieved it by ID and by search. Verified alt text in the attachment metadata. |
| Example | Imported the release's [smoke.json](https://github.com/wormation/plugin-wordpress/blob/v1.0.0/smoke.json) with the named connection. Edit Fields returned ten `postId` items. |

## Errors and authentication

Both application passwords passed **Test connection**. A temporary WordPress
extension mapped a test bearer token to the contributor. Its connection test,
draft creation and authenticated draft read passed. WP-CLI confirmed the
contributor as author.

| Check | Result |
|---|---|
| Invalid application password or bearer token | Test connection returned “plugin connection test returned HTTP 401”. A write with the wrong password and a draft read with the wrong token reported “authentication failed; check the connection (HTTP 401)”. |
| Public posts with the wrong password | WordPress served the public data. Use **Test connection** to verify authentication. |
| Publish as contributor | “access denied; check REST API restrictions and the account's permissions (HTTP 403)”. A direct REST request also returned 403. No post was created. |
| Unknown post | “resource not found; check the site and ID (HTTP 404)” |
| Rate limit on the bench proxy | “throttled; reduce request volume (HTTP 429)” |
| Outage on the bench proxy | “WordPress or its gateway is unavailable; check service health (HTTP 503)”. A write also warned “write may have succeeded; check WordPress before retrying”. |

The application passwords and token were absent from the inspected run
data, error messages and bench logs.

## Upgrade and restore

Installed the published 0.3.3 bundle first and saved, ran and published a
five-post search. Installed 1.0.0 alongside it and reran the old pin.
The authenticated test changes the credential definitions, so the upgrade
needs a new connection. With that selection the draft review returned
**Ready**. Applied the patch, saved, reopened and ran it, then restored
and ran the previous revision. The same five rows came back in order each
time. No node replacement or other setting changes were needed.

## Size limits

| Check | Result |
|---|---|
| 1,000 posts | All pages returned the expected 1,000 distinct IDs in order with both 40 pages of 25 and 100 pages of 10. Separate reads of page two matched both slices. |
| 1,001 posts | Rejected at 25 per page (record limit) and 10 per page (101 pages). Neither run emitted partial results. |
| Four large articles over two pages | Both individual and grouped results passed at exactly 2,097,152 projected JSON bytes, counting the grouped wrapper. Adding one byte failed both modes with “collection exceeds limits”. |
| Run-local PNG files | Downloaded the files as binary inputs with HTTP Request. Exactly 5,000,000 bytes arrived intact. At 5,000,001 bytes the upload node reported “File exceeds 5,000,000 bytes; reduce its size before uploading”. The library still held just one attachment. |

## Interface

In the editor, configured and saved a post search and ran it through
Edit Fields. The screenshots show the WordPress parameters and four
matching articles with ID, status and title. The form explains the site
URL, credential test, modified dates, grouped results and assignment
modes. All eight lookups returned the expected IDs: post, page, user,
author, category, tag, media and featured image.

## Known gaps

- Bearer authentication requires a site extension. The test covered a local
  token provider; it did not cover third-party token issuance or renewal.
- The rate limit and outage came from controlled proxy responses. The
  service tests did not exhaust the entire worker fuel or output budget.
- The release is unsigned. Wormation asks for acknowledgement on activation.
