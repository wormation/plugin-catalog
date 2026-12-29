# Quality levels

A level tells you how well a plugin works. It does not say who made it or
whether you should trust it, and it never replaces a review of the requested
permissions. Each level includes all rules below it and applies to one tested
release only. A [bugfix release](#bugfix-releases) can keep results of the release
before it.

Record each rule in `quality/<package>.json`:

```json
{
  "tested-release": { "status": "done", "evidence": "https://github.com/…" },
  "paging": { "status": "exempt", "reason": "The service returns single records" },
  "pickers": { "status": "todo", "reason": "Projects must be entered by ID" }
}
```

`done` needs a public link to evidence. `exempt` needs a reason why the rule
cannot apply. `todo` says what is missing. Users see these reasons in Wormation.
Bronze rules cannot be exempt. The level is calculated, never entered.

## Bronze: works and requests only the access it needs

| Rule | Evidence |
|---|---|
| `tested-release` | A record of the test described in the [README](../README.md#test-a-release), on a published release. |
| `least-access` | A review of hosts, credentials and lookups against the plugin's purpose. |
| `setup-docs` | Documentation of setup, permissions and known limits. |

## Silver: reliable in production

| Rule | Evidence |
|---|---|
| `maintainer` | A named person or team that handles issues. |
| `automated-tests` | CI that tests every change. |
| `clear-errors` | Tests or documentation for failed sign-in, rate limits and outages. Exempt sign-in when there is no account. |
| `paging` | A read across at least two pages, or documentation of how to page. Exempt if the service has no paging. |
| `safe-upgrades` | A node saved with the previous release runs after the upgrade. Exempt for a first release. |

## Gold: easy to use

| Rule | Evidence |
|---|---|
| `pickers` | Pickers for IDs. Exempt if the service offers no list or needs no IDs. |
| `field-help` | Every field without an obvious meaning has help in the form. |
| `example-flow` | An example flow that ran with this release. |
| `troubleshooting` | Documentation of common problems and their solutions. |
| `screenshots` | At least two screenshots of the current interface. Exempt for credential providers. |

## Platinum: thoroughly verified

| Rule | Evidence |
|---|---|
| `all-operations` | A record that every offered operation passed against the real service or a disposable instance. |
| `current-sdk` | The release uses the stable SDK that was current on the test date. |
| `memory-limits` | A test with large results or files against the documented limits. |

If a rule changes, reassess all entries in the same pull request.

## Bugfix releases

A patch release that only fixes bugs can use a shorter test. It must have the same
manifest and SDK as the release in the catalog, apart from the version and icons. The test covers
the fix, the upgrade, a typical read and write, and one failure. `tested-release` and
`safe-upgrades` always need new evidence. Results that the fix does not affect are carried
over and keep the link to the record that tested them. The new record lists them.

Any other release needs the full test. The steps are in the
[verify-plugin skill](../.agents/skills/verify-plugin/SKILL.md#fast-lane-for-bugfix-releases).
