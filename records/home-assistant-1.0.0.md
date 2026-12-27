# Home Assistant 1.0.0

Test environment, 2026-12-27: a fresh [bench](../bench/) with the published
Wormation v0.71.0 server, worker and Admin UI, PostgreSQL 18, and Home
Assistant 2026.12.3 with demo devices. The HTTPS proxy used a trusted test
certificate. The tenant network rule covered the isolated bench subnet.
The test used a new long-lived access token and no production accounts.

Downloaded the single bundle from [v1.0.0](https://github.com/wormation/plugin-home-assistant/releases/tag/v1.0.0).
Its SHA-256 matched GitHub and both CI artifacts:
`c77e98aa5a9f55912bd6d86f250bde9ad30228726e137962a435ef7d1ad12a11`.
Uploaded it through the Wormation API and checked the installed component
SHA-256 `68394a56b53efb4e6dcf07c0b7b6bb54d87e47b3f35feb35bc446f4aa15a9375`.
The release uses SDK 0.10.0, the latest stable version on the test date.

## Requested access

- The only node, `homeassistant.state`, makes read-only HTTP requests using
  the saved connection. Batches and expressions support one read per input.
  The worker adds the bearer token. A dedicated account limits what the
  token can access.
- The package requests no fixed hosts. Standard HTTPS takes its origin
  from the credential. Other ports require explicit approval of the host
  and port. Private networks also require a tenant rule.
- `choices:entityId` lets the editor request friendly names and IDs from
  `/api/states`. List Entity States uses that same resource at runtime.
  The lookup grant governs the picker; the account's permissions determine
  which states the workflow can read.

## Results

All eleven operations ran with the connection created in the editor.
The fixture switched a demo light off and on directly in Home Assistant
to create logbook entries.

| Operation | Observed output |
|---|---|
| Get Entity State | Outside temperature `15.6`, with attributes and timestamps |
| List Entity States | 126 states, including the temperature sensor |
| Get Entity History | One state for the temperature sensor over the last 24 hours |
| Get Entity Logbook | Two entries for the kitchen light today |
| List Calendars | Two names and entity IDs |
| List Actions by Domain | 63 domains with nested service definitions |
| List Event Listeners | 17 event types with listener counts |
| List Loaded Components | 177 items with the component name in `value` |
| Get Configuration Summary | Version, state, time zone, units, currency and language |
| Get Core State | One item with `state` and `recorder_state` |
| Get API Status | One item with `message` |

Imported the [example](https://github.com/wormation/plugin-home-assistant/blob/v1.0.0/smoke.json),
bound the credential and saved the draft. The expression read the outside
temperature, kitchen light and sun in order: `15.6`, `on`, `below_horizon`.
State and history results omitted `context`. Searching for `Kitchen Lights`
and `light.kitchen_lights` returned the same ID. Revoking the picker grant
blocked lookup while a direct read of `sun.sun` succeeded. Restored the
grant. The checked flow, results, errors and logs from the worker, server,
proxy and Home Assistant contained no test token.

## Upgrade and restore

Installed 0.3.0 first, saved a mapped state read and ran it. The saved
node still worked after installing 1.0.0. Published a 0.3.0 draft with an
explicit origin and an expression, selected the compatible new connection
and reviewed the upgrade. The review returned `Ready`. The complete
temperature item matched before the upgrade, after saving and after
restoring the previous version.

## Errors

The connection test passed before and after saving. Home Assistant handled
the invalid token and missing entity. Separate HTTPS endpoints simulated
rate limiting and downtime with dummy credentials. Messages omit node and
input prefixes.

| Test | Message |
|---|---|
| Invalid token | Home Assistant rejected the token (HTTP 401). Replace the long-lived access token and test the connection. |
| Missing entity | Home Assistant entity sensor.nope was not found |
| Invalid ID | enter a Home Assistant entity ID in domain.object_id form |
| Wrong origin | Home Assistant origin differs from the connection. Check the server and port or clear the origin field. |
| Rate limit | Home Assistant rate limit reached (HTTP 429). Wait before retrying and reduce the polling frequency. |
| Outage | Home Assistant is unavailable (HTTP 503). Check the server and reverse proxy, then retry. |

Credential creation on unapproved port 8123 failed with the requirement
to use an approved host and port.

## Size limits

Created padded demo states directly through the service API and measured
full JSON responses with independent GETs. At 262,144 bytes, Get Entity
State preserved the full attribute. At 262,145 bytes, it failed with
“plugin HTTP response exceeds requested limit”.

Eight padded states brought the list to 2,061,948 bytes. The node returned
134 records and the picker used the last test ID as its missing name.
With a ninth fixture the list measured 2,312,275 bytes. The read failed
with “plugin HTTP response exceeds 2 MiB” and the picker prompted for
manual entry. A direct read of the ninth entity returned the full attribute.
Removed the test states and verified lookup again. Get API Status accepted
eight inputs and rejected nine with the eight-input limit.

## Interface

Added **Home Assistant 1.0.0** in Chromium. With no host configured and
the credential type approved, clicked **Create credential** beside the
connection field. The form explained ports, network access and token
creation. The draft connection test passed. Saving selected **Demo home**
in the node. The node explains the optional origin and entity ID mapping.

The menu showed eleven operations. List Calendars hid the entity picker;
Get Entity State restored it. Searching for `Outside` returned four
matches. Selected **Outside Temperature**, saved and reopened the draft.
The connection and `sensor.outside_temperature` persisted without another
lookup. **Edit Fields** showed Outside Temperature, `15.6` and `°C`.
The three screenshots show the operation menu, picker and completed flow.
The installed package includes the Home Assistant icon. The SVG paths,
colors and viewBox match the [Open Home Foundation logomark](https://github.com/OpenHomeFoundation/brand-assets/blob/5fa4cf7f50cc34966531d6b8eb60f3619eb60314/home-assistant/logo/screen/logomark/HA-logomark-color.svg).

## Known gaps

- Demo devices cover the REST integration. Real hardware and device-specific
  authorization policies were outside this test. The bundle is unsigned.
- History and logbook use the service defaults. The selected REST endpoints
  do not offer paging. For state lists above 2 MiB, use an individual
  entity ID or expression. Searching the picker still fetches the whole list.
- Device control, administration and event subscriptions are outside the
  read-only interface.
