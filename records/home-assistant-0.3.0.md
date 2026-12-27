# Home Assistant 0.3.0

Test environment, 2026-12-27: stock Wormation v0.71.0 server, worker and
Admin UI, PostgreSQL 18 and Home Assistant 2026.12.3 with the demo integration.
The disposable [bench](../bench/) used a trusted HTTPS proxy, an isolated
subnet with a tenant network rule and a fresh long-lived token. The test
used simulated devices only.

Downloaded the [published release](https://github.com/wormation/plugin-home-assistant/releases/tag/v0.3.0)
and compared its single bundle with GitHub's digest and both CI builds.
All matched SHA-256 `8352f76104e8185d6cdc1c524096b5f5fb08b0797a630b52b095fd1da3e78d7d`.
Uploaded the release through the Wormation API and checked the installed
component SHA-256 `2dcdc890905b577fe9119855553a9641f5a874ffc1c31063e7b348bb6553b894`.
SDK 0.10.0 was the latest stable version on the test date.

## Requested access

- One required **Home Assistant** credential. The worker applies the bearer
  token to requests to the saved origin and tests it with `GET /api/`.
  The token inherits its user's permissions. Use a dedicated account.
- No preset hosts. With `hosts_from_credentials`, an administrator can
  approve the type without entering a standard HTTPS host first. We saw
  0.2.0 reject that approval. `tenant_hosts` supports explicit approval of
  custom ports. Private destinations still require a tenant network rule.
- `homeassistant.state` uses HTTP, batches and expressions for one GET per
  valid input. The optional `choices:entityId` permission lets the editor
  request IDs and friendly names from `/api/states`. List Entity States
  reads the same endpoint during execution under the connection's rights.
  Disabling the picker does not restrict workflow reads.

## Results

The demo service exposes unpaged REST resources. The node splits lists in
server order and keeps action definitions grouped by domain. The test
fixture switched a demo light off and back on directly through Home Assistant
to populate the logbook. The plugin itself only reads.

| Operation | Result on the installed release |
|---|---|
| Get Entity State | `sensor.outside_temperature` returned `15.6`, attributes and timestamps. |
| List Entity States | 126 states, including the same temperature sensor. |
| Get Entity History | One historical state for the temperature sensor in the last 24 hours. |
| Get Entity Logbook | Two entries for `light.kitchen_lights` today. |
| List Calendars | Two calendars with names and entity IDs. |
| List Actions by Domain | 63 domains with nested service definitions. |
| List Event Listeners | 17 event types with listener counts. |
| List Loaded Components | 177 names in `value`. |
| Get Configuration Summary | Version, state, time zone, units, currency and language only. |
| Get Core State | One item with `state` and `recorder_state`. |
| Get API Status | One item with `message`. |

Imported the tagged [example flow](https://github.com/wormation/plugin-home-assistant/blob/v0.3.0/smoke.json),
bound the new connection and saved it. The expression mapped the outside
temperature, kitchen light and sun IDs to `15.6`, `on` and `below_horizon`
in order. State and history results omitted `context`.

Searching for `Kitchen Lights` or `light.kitchen_lights` returned the same
ID. Revoking the picker grant blocked lookup while a direct read of `sun.sun`
still succeeded. Restored the grant. The test token did not appear in the
checked flow, results, errors or worker, server, proxy and Home Assistant logs.

## Upgrade and restore

Installed 0.2.0 first, saved a mapped state read and ran it. The saved
node still worked after installing 0.3.0. Published a 0.2.0 draft with an
explicit origin and an expression, selected the compatible new connection
and reviewed the upgrade. The review returned `Ready`. The complete
temperature item matched before the upgrade, after saving and after
restoring the previous version.

## Errors

The connection test passed before and after saving. The invalid token and
missing entity reached the demo service. The bench simulated rate limiting
and an outage at separate HTTPS endpoints with dummy credentials.
Messages omit node and input prefixes.

| Test | Message |
|---|---|
| Invalid token | Home Assistant rejected the token (HTTP 401). Replace the long-lived access token and test the connection. |
| Missing entity | Home Assistant entity sensor.nope was not found |
| Invalid ID | enter a Home Assistant entity ID in domain.object_id form |
| Wrong origin | Home Assistant origin differs from the connection. Check the server and port or clear the origin field. |
| Unapproved port 8123 | use an https:// origin with the approved host and port, without path, query or user information |
| Rate limit | Home Assistant rate limit reached (HTTP 429). Wait before retrying and reduce the polling frequency. |
| Outage | Home Assistant is unavailable (HTTP 503). Check the server and reverse proxy, then retry. |

## Size limits

Created padded demo states directly through the service API and measured
the full JSON responses with independent GETs. At 262,144 bytes, Get Entity
State preserved the full attribute. At 262,145 bytes, it failed with
“plugin HTTP response exceeds requested limit”.

Eight padded states brought the list to 2,061,924 bytes. The node returned
134 records and the picker used the last test ID as its missing name.
With a ninth fixture the list measured 2,312,251 bytes. The read failed
with “plugin HTTP response exceeds 2 MiB” and the picker reported
“Unexpected service response. Enter a value manually.” The individual
read still returned the full ninth attribute. Removed the test states
and verified lookup again. Get API Status accepted eight inputs and
rejected nine with the eight-input limit.

## Interface

In Chromium, added **Home Assistant 0.3.0** to **Outdoor temperature**.
With the credential type approved and no hosts preconfigured, clicked
**Create credential** beside the connection selector. Entered a name,
HTTPS origin and token. **Test connection** passed before saving. The
node selected **Demo home** automatically. The form explains custom ports,
private network approval, token creation, the optional origin and ID mapping.

The menu showed eleven operations. List Calendars hid the entity picker;
Get Entity State restored it. Searching for `Outside` returned four matches.
After selecting **Outside Temperature**, saved and reopened the draft.
The connection and `sensor.outside_temperature` persisted without another
lookup. **Edit Fields** displayed the name, `15.6` and `°C`. The screenshots
show the operation menu, picker and completed flow. The packaged logomark
matches the Open Home Foundation asset's viewBox, paths and colors.

## Known gaps

- History and logbook use Home Assistant's default periods. No arbitrary
  time range, device control, administrative changes or streams are offered.
- The service returns complete lists. A narrower picker search cannot reduce
  the initial response size. On a large installation use individual state
  reads with manually entered IDs or expressions.
- The release is unsigned. No production hardware or device-specific
  permission policies were tested.
