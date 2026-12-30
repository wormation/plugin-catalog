# Quality levels

A level tells you how well a plugin works. It does not say who made it or
whether you should trust it, and it never replaces a review of the requested
permissions. Each level includes all rules below it and applies to one tested
release only.

Record each rule in `quality/<package>.json`:

```json
{
  "tested-release": { "status": "done", "evidence": "https://github.com/…" },
  "paging": { "status": "exempt", "reason": "The service returns single records" },
  "pickers": { "status": "todo", "reason": "Projects must be entered by ID" }
}
```

`done` needs a public link to evidence. A maintainer's note counts as evidence
when published in the test record. Link to the note's section in that record.
`exempt` needs a reason why the rule
cannot apply. `todo` says what is missing. Users see these reasons in Wormation.
Bronze rules cannot be exempt. The level is calculated, never entered.

For any release, a maintainer may confirm earlier results individually after
checking that they still apply. Name the source release for each such result
in the new record and retain its evidence link. Always test `tested-release`
again. Keep older screenshots only after checking that they still show the
current interface and contain no private data. Preserve their original release.
Only [eligible bugfix releases](#bugfix-releases) qualify for a shorter test.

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
`safe-upgrades` always need new evidence. Confirm each unaffected result as above.

Any other release needs the full test. The steps are in the
[verify-plugin skill](../.agents/skills/verify-plugin/SKILL.md#fast-lane-for-bugfix-releases).
