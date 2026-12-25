# Forgejo 2.0.0

Tested on 2026-12-25 in a fresh installation with the published Wormation
v0.65.0 server, worker and Admin UI, PostgreSQL 18 and Forgejo 15.0.2 behind
the bench HTTPS proxy. Uploaded the GitHub release file with SHA-256
`0829b22765abef94463e2a6a23b47e6a2d3d023239ff39c8614bfbc6dd0916a1`.
To recreate the service, run `python3 bench/bench.py up forgejo` and
`bench/setup.sh forgejo`. Remove it with `python3 bench/bench.py down`.

## Requested access

- One Forgejo connection supplies the HTTPS destination and the access token.
  The worker adds the Authorization header. Test connection reads `/api/v1/user`.
  The test used separate tokens for repository work, administrator reads,
  notifications and ActivityPub, and a user-only token to check missing scopes.
- Of 88 node permissions, two allow binary downloads (Forgejo and Downloads).
  Three allow Uploads to send attachments as multipart forms or raw bytes.
  Both modes were exercised.
- The other 83 are optional GET lookups. Across 26 node types, `repo`, `owner`
  and `repository` select a full name, a login or a project under an owner.
  `ref` and `pathBranch` select branches, `labels` and `labelId` select label
  names and IDs, and `releaseId` resolves a tag to an ID. The released Admin UI
  listed these individually under **Manage capabilities**. With all lookups
  off, typing `team/tools` still returned both seeded issues.
  With grants enabled, all 83 returned choices. The first burst reached the
  host's lookup limit after 30 requests. Running the remaining 53 at a slower
  pace returned the expected repositories, branches, label and release.

## Results

| Test | Result |
|---|---|
| Test connection | Passed. An invalid token returned “plugin connection test returned HTTP 401”. |
| List my repositories, page size 1 | One repository on the first page. **Return all pages** returned `site` and `tools` once each. |
| Issues and comments | Created “Improve keyboard navigation” and added a comment. Direct Forgejo reads confirmed the title and comment. The editor flow returned three open issues and excluded the pull request. |
| Pull requests and releases | Found the seeded pull request and release. Downloaded `src/guide.md` from `feature/a` and uploaded it twice. Forgejo listed both attachments at 18 bytes each. |
| [Five example drafts](https://github.com/wormation/plugin-forgejo/blob/v2.0.0/smoke.json) | All ran after binding the connection. Triage returned three issues, Find my work one pull request, Report a failed build zero failed runs, Use the latest release two assets and Read a file one download. The example writes stayed disabled. |
| Upgrade and restore | Saved and ran Get current user with 1.0.0 before uploading 2.0.0. The pinned draft still ran. Following the upgrade notes, removed `baseUrl` and selected the new connection. Review returned `Ready`. The original, upgraded and restored drafts returned the same login. |
| Wrong token | “Forgejo HTTP 401. Reconnect the Forgejo account.” |
| Create issue with only `read:user` | “Forgejo HTTP 403. Check the account scopes and repository permissions.” |
| Missing repository | “Forgejo HTTP 404. Check the identifier, access and enabled features.” |
| Bench rate limit and outage | “Forgejo HTTP 429. Wait for the rate limit to reset.” and “Forgejo HTTP 503. Check Forgejo and verify any write before retrying.” |

Checked returned data and errors for tokens. No test token appeared in the
server, worker, proxy or Forgejo logs.

### Node coverage

Exercised all 35 node types. Comments and Uploads only offer writes. Of the 33
types with reads, 32 passed, including valid empty lists. These are the
successful representative reads, grouped by node:

| Node types | Operations in the same order |
|---|---|
| repository, access, accounts, actions | `userGetCurrent`, `repoListTeams`, `adminSearchUsers`, `ListActionTasks` |
| activity, admin, branches, commits | `repoListTopics`, `adminGetAllOrgs`, `repoListBranches`, `repoGetAllCommits` |
| discussion, downloads, files, identity | `issueGetRepoComments`, `repoGetRawFileOrLFS`, `repoGetContentsList`, `userListEmails` |
| instance, issues, members, notifications | `getVersion`, `issueGetIssue`, `orgListMembers`, `notifyGetList` |
| organizations, packages, people, planning | `orgListCurrentUserOrgs`, `listPackages`, `userListTeams`, `issueListLabels` |
| profile, projects, protection, pulls | `userCurrentListStarred`, `repoGetLanguages`, `repoListBranchProtection`, `repoListPinnedPullRequests` |
| quotas, releases, reviews, runners | `adminListQuotaGroups`, `repoListReleases`, `repoListPullReviews`, `getUserRunners` |
| teams, time, variables, wiki | `orgListTeams`, `issueTrackedTimes`, `getUserVariablesList`, `repoGetWikiPages` |

Notifications needed `read:notification`. Quota groups and wiki pages returned
404 until quotas were enabled and a wiki page existed. The setup includes both.

## Interface

Configured **List issues** in the editor with separate owner and repository
fields. The screenshots show the form and the finished flow with the issue
number, state and title. The form explains paging and how to use dependent
lookups. Protected file patterns and mirror intervals have no format examples
in the form. Issue and pull request numbers require typing or mapping.

## Known gaps

- To reproduce the Federation failure, enable federation, use a connection
  with `read:activitypub` and run `activitypubInstanceActor`. The node reports
  “Unexpected Forgejo response media type”. The same GET to
  `/api/v1/activitypub/actor` returned HTTP 200 with `application/ld+json`
  and the ActivityStreams profile. The [release route](https://github.com/wormation/plugin-forgejo/blob/v2.0.0/src/routes.json)
  accepts only `application/json`.
- The sample covers a subset of 455 operations. No second instance, runner
  jobs, destructive administration or transfers near the size limit were tested.
