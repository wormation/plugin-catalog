# TRMNL 0.1.2

Tested against `https://trmnl.com/api` on 2026-12-26. Uploaded the
[published release](https://github.com/wormation/plugin-trmnl/releases/tag/v0.1.2)
after checking its SHA-256 against GitHub:
`0cf7833a071f2d74d329b93a180649b97ffda7c77d01934da581f61acaabc5a9`.
Used fresh installations with PostgreSQL 18 and published Wormation server,
worker and Admin UI images: v0.67.1 for public reads and v0.68.0 for the
account checks. This was the first published plugin release.

## Requested access

The 11 nodes use one bearer credential. There is no preset host. The
credential supplies the full HTTPS API base URL, including `/api`. Check
that URL before entering the key: the worker authenticates even public
reads and lookups. A public response alone cannot establish account access.

The [manifest](https://github.com/wormation/plugin-trmnl/blob/v0.1.2/manifest.toml)
requests HTTP, batch processing and expressions for API calls, dependent
choices for the forms, 29 lookup grants and four transfer grants. Lookups
select resources such as settings, models and markup versions. Upload
supports raw images and form uploads for archives. Download is for playlist
previews.

Used a scoped Account API key restricted to one disposable private Webhook
setting. The owner confirmed it was off live playlists and mashups. The
workflow needs `read` for the setting and `content` to send data. Approved
only the setting, model and markup version lookups on this installation.
Temporarily enabled the three Upload grants for local size validation,
then removed them. No download grant was needed.

## Results

15 distinct operations succeeded against TRMNL out of
[159 selectable operations](https://github.com/wormation/plugin-trmnl/blob/v0.1.2/OPERATIONS.md).
The count excludes lookup requests, negative tests and repeat runs.

| Area | Successful live checks |
|---|---|
| Public reference (8) | Models, palettes, categories, server IPs, framework, firmware list, firmware for `v2` and flash firmware returned data with a placeholder credential on v0.67.1. |
| Catalog and recipes (1) | List plugins returned three items. Mapped `next_cursor` into the next request with the same page size. The two pages contained six distinct IDs. |
| Plugin setting (4) | List plugin settings, Get plugin setting details, Send data and Get merge variables. List, Find by name and raw mode agreed on the single setting. Its ID, name and Webhook strategy matched direct API reads. |
| Markup (2) | Read markup and List markup versions for `markup_full` matched direct reads. The setting had no saved versions. |

Imported all four [tagged examples](https://github.com/wormation/plugin-trmnl/blob/v0.1.2/examples.json)
and verified the component and credential references. Ran **Update a screen**
after binding the credential, replacing the sample ID and enabling only
its Send data step. The setting started with empty merge variables. The
receipt, a direct GET and Get merge variables all returned `station` as
`Workshop Central` and `trains` as the array `["08:25", "08:55"]`.
This verifies the data stored at TRMNL. No physical display was connected
to the test.

Restored the original empty object with Send data. Both the plugin and
the direct API confirmed the reset. A later read still showed empty
variables. The full markup hash was unchanged. The setting remains with
its owner. No playlists, schedules or device settings were changed.

### Failures

- A dummy key on List plugin settings produced `TRMNL HTTP 401: check the
  account key or renew the token`. A direct GET confirmed 401.
- Preview removal returned 403 through the plugin and directly. A request
  for an unknown setting also returned `TRMNL HTTP 403: check key scopes
  and allowed devices or settings` with the restricted key.
- Invalid path segment: `Check setting_id: invalid or unsupported value`.
  A missing name gave `No exact name match`. Combining Find by name and
  raw mode gave `Choose either Find by name or Raw data`.
- The host blocked Upload without its transfer approvals. With the grants,
  a synthetic binary reference declaring 5,000,001 bytes failed locally
  with `File must be 1–5,000,000 bytes`. No file was transmitted.
- [Tagged fixtures](https://github.com/wormation/plugin-trmnl/blob/v0.1.2/cases.py#L419-L427)
  cover 429 and 500. The [guide](https://github.com/wormation/plugin-trmnl/blob/v0.1.2/README.md#boundaries-and-troubleshooting)
  explains backoff and checking remote state after uncertain writes.

The account key was absent from inspected errors, results and worker,
server and Admin UI logs.

## Interface

The setting picker was blocked before approval. After approval it returned
the expected ID and name. The model picker returned 68 labeled choices.
The dependent version picker with setting and size supplied returned no
choices, matching the empty version list. Earlier public lookups also
returned 29 categories, 68 firmware models and 11 palettes.

Built a read-only departure board in the editor. Find by name supplied
the ID for Get merge variables. A final step extracted just the station
and two departure times. The screenshots show the mapped ID and output.
The form distinguishes setting IDs from webhook UUIDs. In **Get plugin
configuration choices**, the required Resolver ID lacks guidance. Device,
calendar and collection IDs need manual entry or mapping. Their general
list endpoints can expose sensitive data and are blocked in this release.

## Known gaps

- Only the data Webhook strategy was available. TRMNL's
  [image endpoint](https://trmnl.com/api-docs/openapi.yaml) requires
  `webhook_image`. No live upload, preview download or device check-in
  was tested.
- The other three examples, fleet and app inventory, playlists, schedules
  and booking operations were outside the single-setting test. The negative
  write test needs a separate read-only key.
- No live throttling, outage or near-limit payload was induced. The
  release uses SDK 0.6.0.
