# Home Assistant 0.1.1

Tested on 2026-12-25 with the published Wormation v0.65.0 images (server, worker and
Admin UI) and PostgreSQL 18, in a new installation. The release file was downloaded
from GitHub and uploaded. The bundle has the SHA-256
`167c1decf3f3768fc1c8ab8d8bc98930cd935ca2cb1c1f318be6ffda8c5bc77f`. Installation and
tests used the Wormation API. The flows in the screenshots ran in the editor.

The test service was Home Assistant 2026.12.3 with its demo devices, in a container
behind an HTTPS proxy. All accounts and data were made up for the test. The setup is
in [`bench/`](../bench/).

## Requested access

| Request | Purpose |
|---|---|
| Host approved by the administrator | The Home Assistant server |
| Credential: long-lived access token | Signs in to Home Assistant |

No host is preset and there are no lookups. The node only reads data. A Home Assistant token
has all rights of its user, so create a separate user for Wormation.

## Results

| Test | Result |
|---|---|
| Read a sensor, a light and the sun in one run | Succeeded, one item for each entity in the same order |
| Shipped example `smoke.json` | Succeeded |
| **Test connection** with a correct and a wrong token | Reported correctly |
| Unknown entity | Failed as expected: "entity sensor.nope was not found" |
| Invalid entity ID | Failed as expected: "enter a Home Assistant entity ID in domain.object_id form" |
| Wrong token | Failed as expected: "Home Assistant returned HTTP 401" |
| Service answers HTTP 429 or 503 | "Home Assistant returned HTTP 429" and "HTTP 503" without an explanation |
| Upgrade a saved node from 0.1.0 | Ready. Same output, and the restore worked |

No error message or result contained the password or token that was used.

## Interface

The form has four fields with clear names. The server address must be entered in the
connection and again in the node.

## Known gaps

- The node cannot switch devices or call services.
- Entity IDs must be copied from Home Assistant.
- Error messages for a wrong token, rate limits and outages contain only the HTTP status.
- Uses plugin SDK 0.3.0. The current version is 0.6.0.
- Results and files near the documented limits were not tested.
- The release is unsigned. Wormation shows this in the review.
