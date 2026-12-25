# GitHub 3.1.0

Tested on 2026-12-25 against GitHub.com in a disposable private repository
with synthetic data. Used a fresh installation of the published Wormation
v0.65.0 server, worker and Admin UI with PostgreSQL 18. Downloaded the
[v3.1.0 release](https://github.com/wormation/plugin-github/releases/tag/v3.1.0)
and compared its SHA-256 with GitHub before uploading:
`2df19b4dd3b220f0e18c587f08264b7de2f4c0f3c15db4d68736f8abbf3b2540`.

## Requested access

- Both nodes use `api.github.com` with the **GitHub access token** credential.
  The test used a fine-grained token for one repository. The host injects it
  into the Authorization header. **Test connection** reads `/rate_limit`.
- Enterprise Server and Enterprise Cloud on `ghe.com` have separate optional
  credentials whose URLs supply the destination. Only the GitHub.com type was
  approved for live operations. The two local error tests used the Server type
  with dummy credentials in a separate activation.
- `github.repository` handles repository operations. `github.api` handles
  searches, account reads and general API requests. Both need HTTP, expressions
  and batches for requests per item, dependent choices for the form, and
  paged reads, extended pages and larger HTTP bodies for lists and files.
  Neither requests editor lookups. Automatic retries are disabled.

## Results

Exercised 27 distinct operations across the two nodes. The table lists every
operation attempted, including two that were checked only for errors.

| Area | Operations | Result |
|---|---|---|
| Account and repository | `getRateLimit`, `getRepository` | Test connection succeeded with the scoped token and failed with an invalid token. The live reads returned rate information and the private repository. |
| Issues | `createIssue`, `getIssue`, `issues`, `updateIssue` | Created three issues and confirmed their titles independently. With one result per page and a two-page cap, raw mode returned two issues and `hasMore: true`. Closed all three. |
| Search | `searchIssues` | A repository-scoped search for open issues fetched three pages at one result per page. `hasMore` was false. Split mode returned the three expected issue numbers. |
| Branch and file | `getBranch`, `createBranch`, `writeFile`, `getContents`, `getFileText`, `deleteBranch` | Created a branch at the default branch's SHA and wrote a text file. GitHub's decoded contents, raw mode's `text` and Get file as text matched the input. Deleted the branch after closing the PR. |
| Pull requests | `createPullRequest`, `getPullRequest`, `listPullRequestFiles`, `pullRequests`, `updatePullRequest` | Opened a PR, confirmed the head branch independently, checked the changed file and closed the PR without merging. |
| Releases | `createRelease`, `getRelease`, `listReleases`, `deleteRelease` | Created a draft, verified its draft flag directly, found it in the list and deleted it. GitHub returned 404 for the deleted release. |
| Actions | `listWorkflows`, `listWorkflowRuns`, `dispatchWorkflow`, `listVariables` | Both lists returned zero entries. The repository had no workflow to dispatch (404). The token lacked Variables read (403). Direct GitHub requests confirmed both errors. |
| Repository event | `dispatchRepository` | GitHub accepted the synthetic event (204). No workflow ran. |

The [shipped example](https://github.com/wormation/plugin-github/blob/v3.1.0/smoke.json)
ran with the test credential and repository input. Its single result matched
the first item returned directly by GitHub.

Saved and ran **Get repository** with v2.0.0, then reran that pinned node
after installing v3.1.0. Review returned `Blocked` when the resource was
omitted. Following the upgrade guide, selecting **Repository** with the new
credential produced `Ready`. The upgraded and restored drafts both returned
the original repository ID.

| Failure | Node message |
|---|---|
| Invalid token | `GitHub rejected the credential (status 401); check or replace the access token: Bad credentials` |
| Missing Variables permission | `GitHub denied access (status 403). Required token permissions: actions_variables=read. Resource not accessible by personal access token` |
| Missing issue, repository or workflow | `GitHub resource not found (status 404); it may not exist, or it may be private or hidden from this token: Not Found` |
| Empty issue title, confirmed directly | `GitHub request failed with status 422: Validation Failed (title: title can't be blank)` |
| Bench proxy rate limit | `GitHub secondary rate limit (status 429); retry after 60 seconds: Too many requests` |
| Bench proxy outage | `GitHub request failed with status 503: Down for maintenance` |

The token did not appear in inspected run results, errors or server and
worker logs. GitHub's list briefly lagged individual close responses. A
follow-up API check found zero open issues or PRs, zero releases and tags,
and only the unchanged default branch. The three closed issues and closed PR
remain in the test repository's history.

## Interface

Searched for `PR` under Resource and selected **List pull requests** using
the operation search. The editor flow in the screenshots maps the project
into **List issues** and keeps the number and title for each result. IDs
still need manual entry or mapping. Workflow inputs and the comparison field
would benefit from examples.

## Known gaps

- A successful workflow dispatch needs an installed workflow. No workflow
  file was added and no runner was used.
- The negative checks used an invalid credential, a missing repository and
  denied Variables access. An actually revoked token and a second valid token
  excluded from the private repository were unavailable.
- The remaining operations, live Enterprise instances and large transfers
  were outside this check. The release uses SDK 0.5.0.
