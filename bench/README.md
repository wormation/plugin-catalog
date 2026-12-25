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
