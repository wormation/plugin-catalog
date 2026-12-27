# Shopware 1.0.0

Tested on 2026-12-27 in a fresh installation of [Wormation v0.70.0](https://github.com/wormation/wormation/releases/tag/v0.70.0)
using the released server, worker and Admin UI images at revision `298a7c9d`,
PostgreSQL 18 and Shopware 6.7.17.1 with demo data. The shop ran locally
behind an HTTPS proxy with a trusted test CA. Its access tokens expired
after 40 seconds.

Downloaded the single [release asset](https://github.com/wormation/plugin-shopware/releases/tag/v1.0.0),
compared its SHA-256 with GitHub and uploaded that unsigned package unchanged.
The [release workflow](https://github.com/wormation/plugin-shopware/actions/runs/52082812065)
ran 27 Rust tests and verified the package independently.

| SHA-256 | Value |
|---|---|
| Release asset | `b6db8472dbe4f1952f2778d2a02b54b170818433631d19586c0b876be74350e0` |
| Component | `a2ed4eb8d1c787916db8005b3e26a114da329d1925dd48cedb73e2b699becf77` |

The checks are in the [plugin repository](https://github.com/wormation/plugin-shopware/tree/3aa7241242dfe9506e12e032226b407446b2d3db/bench).

## Requested access

| Permission | Purpose |
|---|---|
| Shopware connection and its API base URL | Calls the Admin API of the user's own shop. The package presets no hosts. |
| Access key ID and secret | The worker requests tokens from `<API base URL>/oauth/token`, on the same host. The plugin sees neither the secret nor the token. |
| HTTP, expressions, batches, paged reads, answers up to 10 MB | Reading and writing records on 30 nodes |
| Random values | IDs of new records, so a lost answer can be checked in the shop |
| Binary downloads and uploads | Only on the Download and Upload nodes |
| 201 lookups | Pickers for records, languages and statuses. Each needs its own approval. Without it, users enter the ID. |

The role of the Shopware integration limits what the plugin can do. The
[README](https://github.com/wormation/plugin-shopware/blob/v1.0.0/README.md#permissions)
lists the permissions for common tasks.

## Results

**1,046 operations passed and none failed.** Shopware refused another 59 in this
shop with the expected answer. The [report](https://github.com/wormation/plugin-shopware/blob/3aa7241242dfe9506e12e032226b407446b2d3db/live-checks.json)
lists every operation, and [refused.json](https://github.com/wormation/plugin-shopware/blob/3aa7241242dfe9506e12e032226b407446b2d3db/bench/refused.json)
the answers. Reasons include record types that Shopware blocks for integrations,
steps that need a signed-in user, and services missing in the test shop.

| Test | Result |
|---|---|
| Test connection | Succeeded before and after saving, and for a shop in a subdirectory |
| Create, read, update, search, count and delete | Ran for every record type except `plugin`. Created records had the requested ID. |
| Read all pages | 1,250 records on 13 pages, each exactly once |
| 70 input items | 70 answers in the same order |
| Filters | Same counts as Shopware's own search for six filters |
| Limited roles | Five common tasks passed with only the documented permissions |
| Token renewal | A 45 second run signed in twice. Six parallel runs succeeded. |
| Changed connection | Three changes without the secret were refused. Two valid changes signed in again. |
| Network rules | A redirect and a blocked private address were refused |
| Wrong secret | `the service rejected the sign-in (401); check the client ID, the secret and the Service URL in the connection` |
| Missing permission | `Shopware HTTP 403. missing permissions product:read. Allow this in the role of the Shopware integration.` |
| Unknown ID | `Shopware HTTP 404 … Check the ID and that the record still exists.` |
| Bench rate limit | `the OAuth provider rejected the token request (429)` |
| Bench outage | `the OAuth provider rejected the token request (503)` |
| Large results | Pages and results over the limit stopped with advice to lower the page size or choose fields |

The secret and access tokens did not appear in the server, worker or Admin UI logs.

## Interface

All 201 pickers answered with tokens that expired during the check. Searching,
a second page and choices narrowed by an order worked. A picker without
approval was refused.

The four [example flows](https://github.com/wormation/plugin-shopware/blob/3aa7241242dfe9506e12e032226b407446b2d3db/examples/flows.json)
ran with this release, including a stock update and a shipped order. The
exported file imported again with its writing steps turned off.

Opened a saved flow in the editor, ran it and checked its output. Opened the
product picker and searched by product number. The screenshots show both.

## Known gaps

- The example file inside the `v1.0.0` tag belongs to a release candidate and
  cannot be imported. Use the file on the `main` branch.
- `plugin` records were not tested, because Shopware loads them as code.
- The 59 refused operations have no successful run. Some need an app, a payment
  provider or a signed-in user.
- Files near the limits of 5 MB for uploads and 64 MB for downloads were not tested.
- Only Shopware 6.7.17.1 was tested. The rate limit and outage checks reached the
  sign-in, not a later request.
- 11 of the 1,115 documented endpoints have no operation. The plugin
  [lists them](https://github.com/wormation/plugin-shopware/blob/v1.0.0/OPERATIONS.md).
