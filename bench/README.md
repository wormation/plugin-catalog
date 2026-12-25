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
| `n8n` | `https://n8n.bench.test/api/v1` | Scoped, expiring keys from `n8n.api_key` (see below) |
| `pelican` | `https://pelican.bench.test` | `application` and `client` in `pelican`, one for each API |

For Pelican, run `python3 bench/bench.py up pelican` and then `bench/setup.sh pelican`
once. The Panel uses SQLite and an in-memory mailer. The Application key can read
the picker sources and manage users and servers. The Client key belongs to a
subuser who can read server lists and request a stop, without startup access.
The Riverside node has three free ports and one assigned to a sample server.
There is no Wings daemon. Expect provisioning and power requests to fail.

`https://limit.bench.test` always answers HTTP 429 and `https://down.bench.test`
HTTP 503. Use them to check error messages.

GitLab and Commerce need much more memory than the others. Start only what you test.

`bench.py` also has functions for tests: `install` and `upload` for a release,
`credential`, `run` for a single node, `choices` for lookups, `test_credential` and
`upgrade`. Run tests for different tenants one after the other, because the scripts
share one session.

Pin a new version in `compose.yml` when you test against a newer service, and name
that version in the test record.

## n8n Community Edition

Run `python3 bench/bench.py up n8n` and `bench/setup.sh n8n`. Setup creates an
owner and five inactive workflows, then revokes the setup key. Run this example
once on a fresh bench from the repository root with `PYTHONPATH=bench python3`.
It installs the published plugin without lookup grants and reads three pages:

```python
import bench
import n8n

bench.wait(lambda: any(w.get("online") for w in bench.call("SystemService/ListWorkers").get("workers", [])))
plugin, digest = bench.upload("wormation/plugin-n8n", "v0.1.2", lookups=False)
assert digest == "500cf65975c03a83c981723bb6deb6d508b108a81619fa38f6fe9ac938cab98e"
with n8n.api_key("workflow:list") as key:
    connection = bench.credential(plugin, "n8n API", "Roastery operations",
                                  origin="https://n8n.bench.test/api/v1", api_key=key)
    assert bench.test_credential(connection)["job"]["status"] == "succeeded"
    status, rows, error = bench.run(bench.node(plugin, "api"), {
        "credential": connection, "resource": "workflow", "operation": "getWorkflows",
        "limit": 2, "pages": 3,
    })
    assert status == "succeeded", error
    assert len(rows) == len({row["id"] for row in rows}) == 5
```

Keep the `with` block open while testing in the editor. On exit, the helper
revokes the key and the saved connection stops working. Each block signs in
once, so group related tests to avoid n8n's login rate limit. For other tests, pass
the [required scopes](https://github.com/wormation/plugin-n8n/blob/v0.1.2/OPERATIONS.md)
as separate arguments and approve the corresponding lookups in Wormation.
Run `python3 bench/bench.py down` to delete both databases and the test accounts.
