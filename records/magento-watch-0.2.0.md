# Magento Watch 0.2.0

Tested on 2026-12-25 with the published Wormation v0.65.0 images (server, worker
and Admin UI from `docker/compose.production.yml`) and PostgreSQL 18, in a new
installation. The release was installed through **Marketplace → Open repository**.
The installed bundle has the SHA-256
`f2b092335cb85ebced4dc2f95f8109e3091622b7ab068bc7d1db04ec4c7b3cdd`.

## Requested access

| Request | Purpose |
|---|---|
| Host `magento.watch` | The only service the nodes call |
| `binary-download` for the download node | Saves Composer ZIPs and package diffs |

The plugin requests no credentials and no lookups. Both nodes only read data.

## Results against the public service

| Test | Result |
|---|---|
| Example flow **EOL report** | Succeeded |
| Example flow **Bulletin alert** | Succeeded |
| Example flow **Find and download a patch for review** | Succeeded, including the ZIP download |
| List the full quality patch catalog | Succeeded |
| Get the unknown bulletin `APSB00-00` | Failed as expected: "HTTP 404. Check the ID, release and package compatibility." |
| Get the unknown release `9.9.9` | Failed as expected with the same message |

All 21 operations and both inspectors also passed against the public service in the
[release run](https://github.com/wormation/plugin-magento-watch/actions/runs/51791383425)
for this tag, with Wormation v0.64.0.

## Interface

The node form explains resources, operations, distribution and download limits. The
screenshots show the **Bulletin alert** example with public data.

## Known gaps

- IDs have no pickers. Enter them or map them from a list or search step.
- Downloads near the 64 MiB limit and rate limiting by the live service were not tested.
- The release is unsigned. Wormation shows this in the review.
