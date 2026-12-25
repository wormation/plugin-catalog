# Adobe Commerce 3.0.0

Tested on 2026-12-25 with the published Wormation v0.65.0 images (server, worker and
Admin UI) and PostgreSQL 18, in a new installation. The release file was downloaded
from GitHub and uploaded. The bundle has the SHA-256
`d6c86910c7a81b6befdaf71675c623212c1a0ba605d1ccd00a83b35ee3e07889`. Installation and
tests used the Wormation API. The flows in the screenshots ran in the editor.

The test service was Mage-OS 4.2.0 (based on Magento Open Source 2.4.9), in a
container behind an HTTPS proxy. All accounts and data were made up for the test.
The setup is in [`bench/`](../bench/).

## Requested access

| Request | Purpose |
|---|---|
| Host of the selected connection | The shop, and no other shop |
| Host `ims-na1.adobelogin.com` | Sign-in for Adobe Commerce as a Cloud Service |
| Credential: access token | Signs in to Magento Open Source, Mage-OS and Adobe Commerce |
| Credential: OAuth client | Signs in to Adobe Commerce as a Cloud Service |

There are no lookups. If you do not use the cloud service, you can leave its credential
type and host unapproved.

## Results

| Test | Result |
|---|---|
| Products: create 12, list, filter, sort, get, update | Succeeded |
| Read all 12 products over several pages | Succeeded |
| Categories: tree, create, assign a product, list products, delete | Succeeded |
| Customers: create, list, get | Succeeded |
| Orders: list, get, comment, set status, hold, release | Succeeded |
| Create an invoice and a refund | Succeeded |
| Refund without **Confirm financial action** | Rejected before sending |
| Create a shipment with a comment, add a tracking number | Succeeded |
| Create a shipment without a comment | **Failed** with HTTP 400: "Could not save a shipment" |
| Stores, countries and stocks | Succeeded |
| **Test connection** with a correct and a wrong token | Reported correctly |
| Wrong token | Failed as expected: "The consumer isn't authorized to access Magento_Catalog::products" |
| Unknown SKU | Failed as expected: "The product with SKU "NOPE" does not exist" |
| Service answers HTTP 429 or 503 | Shows the status and the message of the shop |
| Operation that the shop does not have (B2B) | Failed as expected with HTTP 404 |
| Upgrade a saved node from 2.0.0 | Ready. Same output, and the restore worked |

No error message or result contained the password or token that was used.

## Interface

The form shows only the fields of the chosen operation. Labels are clear, but fields such as
**Filters** and **Response fields** need the documentation.

## Known gaps

- Enter a comment when you create a shipment. Mage-OS 4.2.0 rejects the empty comment that
  the node sends otherwise.
- Adobe Commerce, its B2B features and Adobe Commerce as a Cloud Service were not tested.
- Imports, webhooks and events were not tested.
- Records must be entered by ID or SKU.
- Uses plugin SDK 0.4.0. The current version is 0.6.0.
- Results and files near the documented limits were not tested.
- The release is unsigned. Wormation shows this in the review.
