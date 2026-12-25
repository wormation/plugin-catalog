# Postiz 0.1.1

Tested on 2026-12-25 in a fresh Wormation v0.65.0 installation with the
published server, worker and Admin UI and PostgreSQL 18. Downloaded the
[GitHub release](https://github.com/wormation/plugin-postiz/releases/tag/v0.1.1)
and compared its SHA-256 with GitHub before upload:
`8b79b21fe01f71948e4e8fac03fe9e3982c23288f9bad60f2e4932cee95bfa43`.

The [bench](../bench/README.md#postiz) ran the Postiz v2.31.0 image with
PostgreSQL 17.12, Redis 7.4.2 and Temporal CLI 1.5.1. An OAuth exchange
connected one disposable Mastodon 5.0.4 publisher. Both services used internal
Docker networks and verified HTTPS via the bench proxy. Postiz's private IP
filter was disabled in its isolated container for the local OAuth connection.
Only future posts with synthetic text were scheduled.

## Requested access

- The preset `api.postiz.com` serves Postiz Cloud. Self-hosted installations
  need a tenant host. The test approved only the local Postiz hostname and
  two local error endpoints. The latter used dummy credentials.
- One Postiz credential sends an API key in `Authorization` to the configured
  public API base URL. There is no connection test. The plugin needs no
  Mastodon credential.
- `postiz.schedule` uses expressions for input, a clock to reject past times
  and HTTP to find an enabled integration and schedule the post. It has no
  editor lookups or paged reads. Automatic retries are disabled.

## Results

Ran the only operation, **Schedule Post**, using the published
[example](https://github.com/wormation/plugin-postiz/blob/v0.1.1/smoke.json)
with a local reviewer, connection, API URL and integration ID. Queried the
Postiz calendar independently with `GET /api/public/v1/posts` before and
after each decision.

| Check | Result |
|---|---|
| Reject | Schedule and receipt were skipped. The calendar stayed at four entries. |
| Approve | The calendar grew from four to five entries. The new entry was in `QUEUE` with the expected text and ID. |
| Receipt | The next step read `postId` and `scheduledAt`. Input `2027-01-15T12:30:00+02:00` became `2027-01-15T10:30:00.000Z`, matching the calendar. |
| Upgrade and restore | Saved and ran v0.1.0, installed v0.1.1 and ran the pinned flow again. Review reported `Ready` with permission and credential changes. The upgraded draft with its new connection and the restored draft both scheduled one distinct post on approval. |

Repeated setup on a fresh bench. Rejection left the empty calendar unchanged,
approval created one entry, and after the failures below the calendar and
Postiz database still showed one queued post. The local publisher had zero
statuses in the first test. The API key did not appear in inspected node
outputs, errors or the server, worker, proxy and Postiz logs.

| Case | Node message |
|---|---|
| Invalid API key | `Postiz account lookup returned HTTP 401` |
| Unknown channel | `The selected Postiz account is disconnected, disabled, or unavailable` |
| Past time | `Scheduled time must be in the future` |
| Missing offset | `Enter an ISO 8601 time with a UTC offset` |
| Rate limit on the bench proxy | `Postiz account lookup returned HTTP 429` |
| Outage on the bench proxy | `Postiz account lookup returned HTTP 503` |
| Two input items | `Postiz scheduling requires one input item` |

## Interface

Added Postiz in the editor and saved the connection, public API base URL and
integration ID. The URL help explains how to match the credential. The
integration ID has no picker or instructions for finding the value. Read it
from `GET /integrations` under the public API base URL. The screenshots
show the approved branch and its receipt.

## Known gaps

The [guide](https://github.com/wormation/plugin-postiz/blob/v0.1.1/README.md)
documents the one-item limit and ambiguous scheduling outcomes. It lacks
remedies for authentication and rate limit failures. The release uses SDK
0.3.0. Large inputs, Postiz Cloud, other networks and actual delivery were
outside this scheduling check.
