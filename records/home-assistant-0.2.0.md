# Home Assistant 0.2.0

Tested on 2026-12-27 with a fresh installation of the published Wormation
v0.71.0 server, worker and Admin UI, PostgreSQL 18 and Home Assistant
2026.12.3 with the demo integration. The disposable [bench](../bench/)
used a trusted HTTPS proxy, a tenant network rule for the isolated subnet
and a new long-lived access token. No real home or devices were involved.

Downloaded the single bundle from the [release](https://github.com/wormation/plugin-home-assistant/releases/tag/v0.2.0).
Its SHA-256 matched GitHub and the [CI artifact](https://github.com/wormation/plugin-home-assistant/actions/runs/52147675373):
`4f655b817313b4b64cca1e28f2e32fb241d7e5eb9e2f79aba6968a12fcaf120c`.
Uploaded it through the Wormation API and checked the installed component
SHA-256: `0a8cce32a40901153ad31dbed3bc880ac8822757a6c00cec926196c070116a18`.
The release uses SDK 0.10.0, current on the test date.

## Requested access

- The administrator approves the connection's HTTPS host and port. There
  are no preset hosts. The worker applies the bearer token and checks the
  connection with `GET /api/`. A token inherits its user's permissions;
  use a dedicated Home Assistant user.
- The only operation, **Get Entity State**, uses HTTP, batches and expressions
  for one `GET /api/states/{entityId}` per valid input.
- The optional `choices:entityId` grant allows `GET /api/states` on the same
  connection. The worker receives the full list and projects only friendly
  names and IDs. The picker saves the ID. No writes or triggers are offered.

## Results

- **Test connection** succeeded with the new token and failed with an
  invalid token. A manual light ID and a per-item expression both worked
  without the lookup grant. The unapproved lookup failed with
  “Check lookup approval, connection access and the installed version.”
- Imported the tagged [smoke.json](https://github.com/wormation/plugin-home-assistant/blob/v0.2.0/smoke.json),
  bound the connection and saved the draft. The three inputs
  `sensor.outside_temperature`, `light.kitchen_lights` and `sun.sun` returned
  `15.6`, `on` and `below_horizon` in order. Checked the state, attributes
  and timestamps and absence of `context` on the mapped read.
- After approval, both `Kitchen Lights` and `light.kitchen_lights` returned
  the same label and ID. An unmatched search returned no choices. An empty
  search returned 100 choices with truncation. Home Assistant returns the
  list without paging. A narrower search filters it in the worker.
- After revoking the grant, the lookup failed and the saved temperature
  flow still ran. Neither the checked outputs and errors nor the worker,
  server, proxy and Home Assistant logs contained the test token.

## Upgrade and restore

Installed the published 0.1.1 bundle first, saved a mapped state read with
an explicit origin and ran it. The saved version ran again after installing
0.2.0. Published a 0.1.1 draft and reviewed its upgrade with the 0.2.0
connection. The review returned `Ready`. The kitchen light returned the
same item before the change, after saving the upgrade and after restoring
the previous version. The expression and origin stayed in place.

## Errors

The invalid token and unknown entity went to Home Assistant. The bench's
HTTPS endpoints simulated HTTP 429 and 503 using an invalid test token.
Messages below omit the run's node and item prefix.

| Test | Message |
|---|---|
| Invalid token | Home Assistant rejected the token (HTTP 401). Replace the long-lived access token and test the connection. |
| Missing entity | Home Assistant entity sensor.nope was not found |
| Invalid ID | enter a Home Assistant entity ID in domain.object_id form |
| Wrong origin | Home Assistant origin differs from the connection. Check the server and port or clear the origin field. |
| Rate limit | Home Assistant rate limit reached (HTTP 429). Wait before retrying and reduce the polling frequency. |
| Outage | Home Assistant is unavailable (HTTP 503). Check the server and reverse proxy, then retry. |

## Size limits

Created temporary states directly through the demo server's REST API.
Adjusted an ASCII padding attribute and measured each complete JSON reply
with a separate GET. At 262,144 bytes the plugin returned the full attribute.
At 262,145 bytes the item failed with “plugin HTTP response exceeds requested
limit” and no output. A subsequent read of `sun.sun` passed.

With eight padded states, the list measured 2,061,933 bytes. Searching for
the last fixture worked and used its ID as the missing friendly name.
With a ninth state, the list measured 2,312,266 bytes, above the worker's
2 MiB limit. The picker reported “Unexpected service response. Enter a value
manually.” A direct read of that ninth ID succeeded. Removed the test states
and verified that the light lookup worked again.

## Interface

Built **Outdoor temperature** in Chromium. The connection came before
Operation in the sidebar and expanded view, including keyboard navigation.
The form explains the operation, optional origin and ID mapping. Searched
for `Outside`, selected **Outside Temperature**, saved and reopened the draft.
The connection and `sensor.outside_temperature` persisted. Opening the form
and reopening the draft issued no lookup. The screenshots show the search
and a completed run with **Edit Fields** keeping the sensor name, `15.6`
and `°C`.

## Known gaps

- Large installations whose state list exceeds 2 MiB need manual IDs or
  expressions. Narrowing the search cannot reduce the server response.
- Real hardware, production outages and device-specific permissions were
  outside the demo. The release is unsigned.
