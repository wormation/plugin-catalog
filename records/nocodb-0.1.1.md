# NocoDB 0.1.1

Tested on 2026-12-25 with the published Wormation v0.65.0 images (server, worker and
Admin UI) and PostgreSQL 18, in a new installation. The release file was downloaded
from GitHub and uploaded. The bundle has the SHA-256
`96712ee4b51c1353fb9c6b0af714c201048e4d451aee29ef3d138c178bff9815`. Installation and
tests used the Wormation API. The flow in the screenshots ran in the editor.

The test service was NocoDB 2026.12.0, in a container behind an HTTPS proxy. All
accounts and data were made up for the test. The setup is in [`bench/`](../bench/).

## Requested access

| Request | Purpose |
|---|---|
| Host `app.nocodb.com` | NocoDB Cloud |
| Another host approved by the administrator | Your own NocoDB server |
| Credential: API token | Signs in to NocoDB |

There are no lookups. If you use your own server, you can leave `app.nocodb.com` unapproved.

## Results

| Test | Result |
|---|---|
| Create 250 records from 250 input items | Succeeded |
| Get and update a record, then read it again | Succeeded, the change was saved |
| Read 250 records in three pages of 100 | Succeeded, no record missing or repeated |
| Stop after two of three pages | Succeeded, `nextPage` is 3 |
| All six filter comparisons | Returned the correct number of records |
| Filter without a match | Succeeded with an empty list |
| Shipped example `smoke.json` | Succeeded |
| Write a field that is not listed as writable | Rejected before sending |
| Write a listed field that the table does not have | **Succeeded without the field.** NocoDB drops it without a warning, also outside Wormation |
| Write text into a number field | Failed as expected, but only with "NocoDB returned HTTP 422". NocoDB names the field and the wrong value |
| Wrong token, read and write | Failed as expected: "denied the request (HTTP 401); check the token and base permissions" |
| Unknown record | Failed as expected: "the NocoDB record or table was not found (HTTP 404)" |
| Unknown table | Failed as expected, but the message points to the filter |
| Service answers HTTP 429 or 503 | "NocoDB returned HTTP 429" and "HTTP 503" without an explanation |
| Upgrade a saved node from 0.1.0 | Ready. Same output, and the restore worked |

No error message or result contained the password or token that was used.

## Interface

The form shows only the fields of the chosen operation. The API address must be entered in
the connection and again in the node. Field labels are short and have no help texts.

## Known gaps

- Check the names under **Writable fields**. NocoDB ignores names that the table does not
  have, and the flow still succeeds.
- Base and table IDs must be copied from NocoDB.
- A list returns one item with all records. Use **Split Out** to process them one by one.
- The credential has no connection test.
- The node cannot delete records.
- NocoDB Cloud was not tested.
- Uses plugin SDK 0.3.0. The current version is 0.6.0.
- Results and files near the documented limits were not tested.
- The release is unsigned. Wormation shows this in the review.
