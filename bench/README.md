# Test bench

Runs published Wormation images next to disposable services, so a plugin can be
tested like a user would run it. Everything stays on this computer.

You need Docker, `gh`, Python 3.11 or later and a `wormation` checkout next to this
repository with the Admin UI dependencies installed (for its `buf` command and API
definitions).

```sh
python3 bench/bench.py up wordpress paperless   # Wormation and the services
bench/setup.sh wordpress paperless              # accounts, tokens and sample data
python3 bench/bench.py down                     # removes everything, including data
```

Open Wormation at <http://127.0.0.1:18484>. `up` prints the login. Passwords and
tokens are created for each installation and kept in `bench/.state/`, which is not
committed.

| Service | Address in connections | Sign-in |
|---|---|---|
| `wordpress` | `https://wordpress.bench.test` | `ada` with `wp-ada`, contributor `bea` with `wp-bea` |
| `nextcloud` | `https://nextcloud.bench.test` | `ada` with `nc-token` |
| `paperless` | `https://paperless.bench.test` | `pl-token`, or `ada` with `SERVICE_PASSWORD` in `env` |
| `homeassistant` | `https://homeassistant.bench.test` | `ha-token` |
| `gitlab` | `https://gitlab.bench.test` | `API` or read-only `RO` in `gl-tokens` |
| `forgejo` | `https://forgejo.bench.test` | `fj-work` for repository checks, `fj-read` for missing scope, `fj-admin` for administration reads, `fj-extra` for notifications and the ActivityPub actor |
| `commerce` | `https://commerce.bench.test` | `co-token` |
| `nocodb` | `https://nocodb.bench.test` | `token` in `nocodb`, with the IDs of an empty table |
| `mastodon` | `https://mastodon.bench.test` | `ada` reads and `bea` publishes (see below) |

`https://limit.bench.test` always answers HTTP 429 and `https://down.bench.test`
HTTP 503. Use them to check error messages.

GitLab and Commerce need much more memory than the others. Start only what you test.

`bench.py` also has functions for tests: `install` and `upload` for a release,
`credential`, `run` for a single node, `choices` for lookups, `test_credential` and
`upgrade`. Run tests for different tenants one after the other, because the scripts
share one session.

Pin a new version in `compose.yml` when you test against a newer service, and name
that version in the test record.

## Mastodon

Run `python3 bench/bench.py up mastodon` and `bench/setup.sh mastodon` once on a
fresh bench. The web service, PostgreSQL and Redis share an internal network.
Only the HTTPS proxy connects it to the bench. No federation jobs run.

Setup creates two confirmed users with `tootctl` and 45 public posts by `ada`.
Both tokens have `read:accounts` for **Test connection**. Only `ada` has
`read:statuses` and only `bea` has `write:statuses`. Keep the tokens in the
disposable database. After installing the plugin, use this in a Python test
from the repository root (`plugin` is the result of `install` or the first
value returned by `upload`):

```python
from bench import bench

rows = bench.compose("exec", "-T", "mastodon-db", "psql", "-U", "mastodon", "-Atc", """
    SELECT a.username, t.token FROM oauth_access_tokens t
    JOIN users u ON u.id = t.resource_owner_id
    JOIN accounts a ON a.id = u.account_id
    WHERE t.revoked_at IS NULL
""")
credentials = {}
for row in rows.splitlines():
    user, token = row.split("|", 1)
    credentials[user] = bench.credential(plugin, "Mastodon account", f"Mastodon {user}",
                                        origin="https://mastodon.bench.test", token=token)
```

Look up `ada`, list 40 statuses and pass the last ID as **Max ID** to get the
remaining five. For writes, check `text`, `visibility`, `spoiler_text` and
`in_reply_to_id` in the `statuses` table. `python3 bench/bench.py down` removes
the database, tokens and posts.
