# Wormation plugin catalog

Plugins that the Wormation team has tested. Wormation shows them under
**Settings → Plugins → Plugin catalog**, with a [quality level](docs/quality.md) and
screenshots.

This repository holds descriptions and images only. Plugins are still downloaded
from the releases of their own repositories, and Wormation installs a curated
plugin only if the file has the SHA-256 recorded here.

Each entry covers **one release**. A new plugin release changes nothing until
someone tests it and updates the entry. Community plugins follow the same rules
as plugins from the Wormation organization.

## Files

| Path | Contents |
|---|---|
| `plugins/<package>.json` | Description, repository, tested release and screenshots |
| `quality/<package>.json` | Result and evidence for every quality rule |
| `rules.json` | Quality rules shown in Wormation. [Explained here](docs/quality.md) |
| `records/<package>-<version>.md` | Record of the test on that release |
| `images/<package>/` | Screenshots and thumbnails, named by SHA-256 |
| `v1/catalog.json` | Generated file that Wormation reads. Do not edit it. |

After a merge to `main`, `v1/` and `images/` are published at
`https://wormation.com/plugin-catalog/`. Installed servers depend on this
address and format: add fields without changing existing ones, and use a new
directory for a breaking change.

## Test a release

1. Install the published release on a stock Wormation release: through the
   Marketplace, or by uploading the file from the GitHub release page after
   comparing its SHA-256.
2. Compare the requested hosts, credentials and lookups with the plugin's
   purpose.
3. Run a representative read and, where offered, a write or trigger against the
   real service or a disposable instance. Try one failure, such as an invalid
   credential.
4. Record the environment, results and known gaps in `records/`. Leave out
   secrets and account details.

A patch release that only fixes bugs can use a
[shorter test](docs/quality.md#bugfix-releases).

Coding agents can follow the [verify-plugin skill](.agents/skills/verify-plugin/SKILL.md).
Its script lists what a release contains and requests:

```sh
uv run .agents/skills/verify-plugin/scripts/facts.py wormation/plugin-wordpress
```

## Add or update a plugin

You need [uv](https://docs.astral.sh/uv/).

1. Write `plugins/<package>.json` and `quality/<package>.json`. Copy an existing
   pair as a start. `icon` is optional and takes a Wormation icon name.
2. Add up to six screenshots. The command converts them to WebP, removes
   metadata and creates the thumbnail:

   ```sh
   uv run catalog.py image <package> screenshot.png \
     --release v1.2.0 --alt "Example node with Create record selected" --caption "Create a record"
   ```

3. Build and check:

   ```sh
   uv run catalog.py build
   uv run catalog.py check
   uv run catalog.py verify <package>
   ```

4. Open a pull request and link the test record.

`category` is one of `commerce`, `communication`, `content`, `development`,
`files`, `productivity`, `smart-home` or `other`. `requires` lists credential
providers from this catalog that must be installed first.

Keep replaced images for at least seven days, because servers may still use an
older copy of the catalog. Git history keeps every published image, so check
screenshots for private data before you push.

To test the tools, run `uv run tests/test_catalog.py` and `uv run tests/test_facts.py`.
