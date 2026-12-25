# WordPress 0.3.3

Tested on 2026-12-25 with the published Wormation v0.65.0 images (server, worker and
Admin UI) and PostgreSQL 18, in a new installation. The release was installed from
its GitHub repository through the marketplace. The bundle has the SHA-256
`2fad40bc7db887d10f2299bcccfb6ca3f4b7ab196d41decfab3b19b34c6b2156`. Installation and
tests used the Wormation API. The flows in the screenshots ran in the editor.

The test service was WordPress 7.2, in a container behind an HTTPS proxy. All
accounts and data were made up for the test. The setup is in [`bench/`](../bench/).

## Requested access

| Request | Purpose |
|---|---|
| Host of the selected connection | The WordPress site, and no other host |
| Credential: application password or token | Signs in to the site |
| `binary-upload` for the upload node | Sends the selected file |
| Eight lookups | Fill the pickers for posts, pages, users, authors, categories, tags and media |

No host is preset. An administrator approves each lookup separately.

## Results

| Test | Result |
|---|---|
| Posts and pages: list, get, create, update | Succeeded |
| Users: list, get, create, update | Succeeded |
| Media: list, get, update | Succeeded |
| Categories and tags: find | Succeeded |
| Download an image, upload it, set the alt text, create a draft with it | Succeeded |
| Read all of 111 posts over several pages, and page 2 alone | Succeeded, no post missing or repeated |
| All eight lookups | Returned the matching records |
| Shipped example `smoke.json` | Succeeded |
| Unknown post ID | Failed as expected with HTTP 404 |
| Publish with an account that may only write drafts | Failed as expected with HTTP 403 |
| Wrong application password, write or read a draft | Failed as expected: "authentication failed; check the connection" |
| Wrong application password, read public posts | **Succeeded.** WordPress ignores the wrong password for public content |
| Service answers HTTP 429 | "throttled; reduce request volume" |
| Service answers HTTP 503 | "request rejected; check the input and site settings", which points to the wrong cause |
| Upgrade a saved node from 0.2.0 | Ready after removing the old `siteOrigin` setting. Same output, and the restore worked |

No error message or result contained the password or token that was used.

## Interface

The form offers pickers for all IDs and explains the settings that are not obvious, such as
**Grouped page** and the modification dates.

## Known gaps

- The credential has no connection test. A wrong application password goes unnoticed while
  a flow only reads public content.
- An outage of the site is reported as rejected input.
- Sign-in with a bearer token was not tested.
- Results and files near the documented limits were not tested.
- The release is unsigned. Wormation shows this in the review.
