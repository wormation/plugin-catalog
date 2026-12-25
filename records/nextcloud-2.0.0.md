# Nextcloud 2.0.0

Tested on 2026-12-25 with the published Wormation v0.65.0 images (server, worker and
Admin UI) and PostgreSQL 18, in a new installation. The release was installed from
its GitHub repository through the marketplace. The bundle has the SHA-256
`02f0321629b3d01f1decb3cc982c63026c2003e7768c54ac12dbbc96b1526ca4`. Installation and
tests used the Wormation API. The flows in the screenshots ran in the editor.

The test service was Nextcloud 32.0.15 with Talk 22.0.20 and Deck 1.16.9, in a
container behind an HTTPS proxy. All accounts and data were made up for the test.
The setup is in [`bench/`](../bench/).

## Requested access

| Request | Purpose |
|---|---|
| Host of the selected connection | The Nextcloud server, and no other host |
| Credential: user name and app password | Signs in to Nextcloud |

No host is preset and there are no lookups. **Nextcloud Changes** compares data and needs
no access. An app password has all rights of its account, so use an account with only the
access that the flow needs.

## Results

| Test | Result |
|---|---|
| Server status and current user | Succeeded |
| Files: list, create folder, upload, copy, move, delete | Succeeded |
| Download a text file | Succeeded |
| Download a PNG, JPG or PDF file | **Failed**: "Nextcloud transport failed; check destination and host limits" |
| Upload without overwriting an existing file | Rejected as expected with HTTP 412 |
| Shares: create and delete | Succeeded |
| Talk: create a room, send and read messages | Succeeded |
| Deck: list boards and stacks, create and list cards | Succeeded |
| Calendars: list, create an event, list events | Succeeded |
| List users in two pages with `limit` and `offset` | Succeeded |
| Create a user | **Failed** with HTTP 403. Nextcloud requires a password confirmation that an app password cannot give |
| **Nextcloud Changes** with two lists | Succeeded |
| **Test connection** with a correct password | **Failed** with HTTP 412. The documentation suggests `user.current` instead, which works |
| Wrong password | Failed as expected: "HTTP 401" |
| Missing file, and Deck switched off | Failed as expected: "HTTP 404" |
| Service answers HTTP 429 or 503 | "HTTP 429" and "HTTP 503" without an explanation |
| Upgrade a saved node from 1.0.1 | Ready. The node runs, and the restore worked. The output has a new shape, as documented. **Keep input and snapshot** restores the old one |

No error message or result contained the password or token that was used.

## Interface

Many fields show the technical name of the setting, such as `path`, `userid` or `stack`,
without an explanation.

## Known gaps

- Images, PDFs and other binary files cannot be downloaded.
- **Test connection** fails even if the connection works.
- Error messages mostly contain only the HTTP status.
- Tasks, contacts, webhooks, groups, notifications and the remaining Deck and Talk
  operations were not tested.
- Uses plugin SDK 0.3.0. The current version is 0.6.0.
- Results and files near the documented limits were not tested.
- The release is unsigned. Wormation shows this in the review.
