# Google Calendar 0.2.0

Tested [v0.2.0](https://github.com/wormation/plugin-google-calendar/releases/tag/v0.2.0)
on 2026-12-29 in a fresh installation with the published Wormation v0.78.0
server, worker and Admin UI and PostgreSQL 18. Installed Calendar alone
through **Marketplace → Open repository**. The account owner authorized
**Read and write** for the test. All live event writes used a dedicated
test calendar with no guests.

The [CI candidate](https://github.com/wormation/plugin-google-calendar/actions/runs/52561901974)
and [published download](https://github.com/wormation/plugin-google-calendar/actions/runs/52562550475)
were identical. The Marketplace preview and installed origin matched the
bundle digest. The bundle is unsigned. The tagged example matched both the
installed node and its credential type. The build used SDK 0.13.0, the
current stable version on the test date.

| Artifact | SHA-256 |
|---|---|
| v0.2.0 bundle | `6365e4d713eb7b55963f330b416b8135ffb1519369ebc3c87e825c88ab1268e6` |
| v0.2.0 component | `2c77c7fc64a59b6c206bc3a9c7106f0bae659405ac706794b0764687be505a84` |

## Requested access

The installation started disabled. The [manifest](https://github.com/wormation/plugin-google-calendar/blob/v0.2.0/manifest.toml)
and Marketplace review agreed on three hosts, one OAuth credential and one
optional lookup. No shared Google provider was installed.

| Request | Purpose |
|---|---|
| `accounts.google.com` | Google consent |
| `oauth2.googleapis.com` | Exchange the authorization code and refresh the token |
| `www.googleapis.com` | List calendars and call the Calendar events API |
| Google · Calendar | **Read only** (default) uses `calendar.events.readonly` for GET. **Read and write** uses `calendar.events` for GET, POST and PATCH. Access is fixed when creating the credential. |
| `choices:calendarId` | Both access levels request `calendar.calendarlist.readonly`. The picker needs separate approval for GET `/calendar/v3/users/me/calendarList`. |
| Expressions, batch, clock and paged reads | Map per-item values, process multiple inputs and keep the same seven-day interval across pages and batches. |

## Results

All three operations ran against Google using the published plugin.

| Check | Observation |
|---|---|
| List events | The default seven-day window returned zero rows. A fixed window with two events yielded two rows in start order. **Combine events into one item** returned both events in one array and a null continuation token. |
| Create event | Created a timed event in `Europe/Berlin` and a one-day event with an exclusive end date. A fresh List after each create matched the returned Google ID, title, confirmed status and both boundaries. |
| Update event | Changed both titles and moved the timed event from 09:00–09:30 to 10:00–10:45 and the all-day event forward one day. Fresh reads confirmed unchanged IDs, new titles and times, the timed event's zone and the exclusive end date. The final List returned both IDs in order. |
| [Example flow](https://github.com/wormation/plugin-google-calendar/blob/v0.2.0/smoke.json) | Imported the flow, selected the authorized connection and test calendar, saved and reopened it. The original fixed window and one-page limit returned zero rows successfully. |
| Unknown calendar | The read failed with “Google Calendar returned HTTP 404 Not Found: check the calendar, event ID, and permissions”. |

Checked 20 run records, 33 output items and the server, worker and Admin UI
logs for common Google access token, refresh token, client secret and bearer
token patterns. No matches were found.

### Upgrade and restore

The previous release requests six hosts and requires the retired Google
provider. It stayed off the live bench. The maintainer approved a separate
[upgrade test](https://github.com/wormation/plugin-google-calendar/blob/v0.2.0/parity.py#L203-L229)
with the published bundles, simulated OAuth and Calendar responses, and
only the three hosts above approved.

Seeded a disposable tenant on Wormation v0.76.0 with Google provider v0.1.0
and Calendar v0.1.1. Saved and published a List node. After the host
upgrade and v0.2.0 installation, the pinned read still ran. With a fresh
read-only connection and **Combine events into one item** enabled, the
upgrade review returned `Ready`. Applied the patch, saved and reopened the
draft. Its published revision stayed unchanged. The pinned, upgraded and
restored reads issued the same two GETs and returned the same events, page
token and time zone. No writes were replayed.

## Interface

In the editor, entered the full group calendar ID, saved the draft and
verified the value after reopening. Lookup failed before approval. After
approval, searching by name and choosing the owner result restored the same
full ID. For **Update event**, loaded input from List and dragged `id` from
the input field picker into **Provider event ID**. This inserted
`{{ $json.id }}`. Event IDs come from individual rows; there is no separate
event search dialog. The form distinguishes `id` from `iCalUID` and explains
write access, date formats, time zones, paging and combined output.

The screenshots show the List configuration with the calendar ID masked
and a completed run. Edit Fields mapped the title and selected the timed
start or the all-day date with `{{ $json.start.dateTime ?? $json.start.date }}`.

## Size limits

The [installed release tests](https://github.com/wormation/plugin-google-calendar/blob/v0.2.0/parity.py)
used a worker built from Wormation v0.78.0 with loopback transport. Both
access levels returned 1,000 ordered events across ten pages of 100. A
512 KiB response containing 100 events succeeded. One extra byte failed.
Oversized combined and multi-input results hit the documented 1 MiB
per-result and 2 MiB aggregate limits. A repeated page token stopped the read.

## Known gaps

- Large pages, revoked refresh, read-only write rejection, unknown event
  IDs, quota errors, outages and lost write replies used simulated responses.
  The fixture denied read-only writes before HTTP and did not retry lost
  writes. Live checks used an edit connection and small lists.
- The upgrade used simulated transport. Existing flows need their old
  provider and grants until migration. Check downstream item counts before
  switching to separate event rows.
