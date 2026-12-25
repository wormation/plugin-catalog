# GitLab 5.0.0

Tested on 2026-12-25 with the published Wormation v0.65.0 images (server, worker and
Admin UI) and PostgreSQL 18, in a new installation. The release file was downloaded
from GitHub and uploaded. The bundle has the SHA-256
`7a84618c0e97a2b5fc8989f0b855f7eee0c7dae6041c0407a33a829a65e747ff`. Installation and
tests used the Wormation API. The flows in the screenshots ran in the editor.

The test service was GitLab CE 19.7.0 with one runner, in a container behind an
HTTPS proxy. All accounts and data were made up for the test. The setup is in
[`bench/`](../bench/).

## Requested access

| Request | Purpose |
|---|---|
| Host approved by the administrator | The GitLab server |
| Credential: access token | Signs in to GitLab |
| `binary-download` for the download node | Saves files, archives and artifacts |

No host is preset and there are no lookups. **Custom request** can call every endpoint that
the token allows. Use a token with `read_api` if the flow only reads.

## Results

| Test | Result |
|---|---|
| Issues: create 25, list, get, comment, close | Succeeded |
| List 25 issues over three pages | Succeeded, all 25 returned |
| Merge requests: create, list, show changes, comment, approve, merge | Succeeded |
| Repository: file tree, file, release, list releases | Succeeded |
| Projects: list, list of a group, create a label, search | Succeeded |
| Pipelines: list, start, read the job log | Succeeded |
| Download a raw file, a repository archive and a job artifact | Succeeded |
| Custom request | Succeeded |
| Shipped example `smoke.json` | Succeeded |
| **Test connection** with a correct and a wrong token | Reported correctly |
| Write without **Confirm this GitLab write** | Rejected before sending |
| Write with a read-only token | Failed as expected: "HTTP 403: check token scope and project permissions" |
| Wrong token | Failed as expected: "HTTP 401: check the GitLab credential" |
| Unknown issue and project | Failed as expected: "HTTP 404: resource missing or hidden from the token" |
| Service answers HTTP 429 | "rate limit exceeded; retry after 60s" |
| Service answers HTTP 503 | "GitLab service error" |
| Upgrade a saved custom request from 4.0.0 | Ready after setting **Resource** as documented. The upgraded node returned the same number of issues |
| Upgrade a saved issues node from 4.0.0 | **Blocked.** Version 5 combined the nodes, so it must be replaced by hand. The old node still runs on 4.0.0 |

No error message or result contained the password or token that was used.

## Interface

Resource and operation are searchable, and the form shows only the fields of the chosen
operation. Labels include the expected format, but no field has a help text.

## Known gaps

- Nodes for issues, merge requests, projects, repositories and CI/CD from 4.x must be
  replaced by hand. The documentation describes the steps.
- Projects, issues and other records must be entered by ID or path.
- Fewer than 30 of the 140 operations were tested.
- Uses plugin SDK 0.4.0. The current version is 0.6.0.
- Results and files near the documented limits were not tested.
- The release is unsigned. Wormation shows this in the review.
