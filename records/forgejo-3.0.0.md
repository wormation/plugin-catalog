# Forgejo 3.0.0

Tested on 2026-12-26 with the released [Wormation v0.68.0](https://github.com/wormation/wormation/releases/tag/v0.68.0)
server, worker and Admin UI, PostgreSQL 18 and Forgejo 17.0.4. The disposable
installation used synthetic data, trusted HTTPS and a tenant network rule
limited to the test subnet. A second 17.0.4 instance received hooks, mirrors
and federation traffic. Forgejo 15.0.2 supplied a compatibility check for
the instance actor.

Downloaded the single [GitHub release asset](https://github.com/wormation/plugin-forgejo/releases/tag/v3.0.0).
Its SHA-256 matched GitHub, an independent download and the main CI build:
`83325afd4335fbb8b05cc40410cf0d7eab7202f1304c0311b128e82e820c26f0`.
The uploaded component matched the example pins:
`9a32aa2462e3fa7b73be69c68ecb9919d856684c4a3788cae81622976cdb2245`.
The [release workflow](https://github.com/wormation/plugin-forgejo/actions/runs/51933717257)
ran contract, Rust and installed simulation tests and independently verified
the package. The [crate manifest](https://github.com/wormation/plugin-forgejo/blob/v3.0.0/Cargo.toml)
pins [Plugin SDK 0.8.0](https://github.com/wormation/plugin-sdk/releases/tag/v0.8.0),
the current stable release on the test date.

For the live tests we uploaded the downloaded file to the stock installation.
A separate Marketplace installation checked that the preview named the
correct repository and tag and that the installed origin retained the
download's SHA-256. That check used a local worker with simulated HTTP
responses. It also checked MCP discovery, all 454 selectors and rejection
of `userCurrentPostKey` before HTTP. Only the stock installation contributes
to the live operation results.

## Requested access

Compared the [manifest](https://github.com/wormation/plugin-forgejo/blob/v3.0.0/manifest.toml)
with the installed permission requests and the forms for all 35 node kinds.
Automatic retries are off. Keep administrator credentials separate from
routine repository access.

| Request | Purpose and scope |
|---|---|
| Forgejo connection | The worker adds the token header for the connection's HTTPS origin. The installation can have a base path. No preset hosts or generic HTTP credential. Test connection reads `/api/v1/user`. |
| HTTP and expressions | Resolve workflow inputs and call the selected operation. Six node kinds support batches. |
| Binary downloads and response envelopes | Repository files and the Downloads node's archives, raw or LFS files, artifacts and run logs. |
| Raw and multipart uploads | Only the Uploads node sends file data to issue, comment or release attachments. |
| 135 optional lookup grants on 30 kinds | Each authorizes one declared GET. A lookup can resolve a repository, label, branch, issue, pull request, review, account, job or other service ID. Approve only the fields needed for the workflow. |

The [API inventory](https://github.com/wormation/plugin-forgejo/blob/v3.0.0/OPERATIONS.md)
excludes 58 of 512 operations. Three require Basic or reverse-proxy authentication,
one requires a job token, ten require signed federation requests and 44 require
protected handling of sensitive inputs or results. The [API observations](https://github.com/wormation/plugin-forgejo/blob/v3.0.0/PROVENANCE.md)
explain why credentials, registration tokens and OAuth client secrets must
stay out of ordinary node results. The administrator key action targets a
specific user and never replaces personal key creation.

The maintainer reviewed the 35 administrator operations and 31 sensitive
operations. All administrator operations and all sensitive writes require
confirmation. The 11 sensitive reads without confirmation return information
about non-admin runners, Actions secret metadata or OAuth applications.
Hook and access token IDs require manual entry because listing those records
could expose private data. The [lookup guide](https://github.com/wormation/plugin-forgejo/blob/v3.0.0/README.md#look-up-values)
lists the inputs, prerequisites and values saved.

## Results

**All 454 operations passed** in one [fresh run](https://github.com/wormation/plugin-forgejo/pull/2#issuecomment-8091475918)
on Forgejo 17.0.4: 237 GET, 83 POST, 27 PUT, 22 PATCH and 85 DELETE.
The [operation results](forgejo-3.0.0-operations.md) list each action and
its observed result. Setup calls earned no coverage. Reads matched Forgejo
directly. Independent checks confirmed writes, including token revocation,
delivery of a test hook and a commit pushed to a peer. The ActivityPub
instance actor returned the expected ID in both direct and raw output on
17.0.4 and 15.0.2.

Eight list responses matched empty results: five quota lists, issue
templates, pinned pull requests and the user's job search. These checks
cover the empty response only. All 135 [lookup grants](forgejo-3.0.0-operations.md#lookup-grants)
returned choices.

An anonymous read of the public test repository returned 200. With an invalid
token both Forgejo and the installed node returned 401. With a read-only token,
both refused issue creation with 403. A separate read confirmed the issue
did not exist. A valid connection then read the repository successfully.

| Failure | Message from the installed node |
|---|---|
| Invalid token | Forgejo HTTP 401. Reconnect the Forgejo account. |
| Read-only token on issue creation | Forgejo HTTP 403. Check the account scopes and repository permissions. |
| Missing repository | Forgejo HTTP 404. Check the identifier, access and enabled features. |
| Rejected binary issue attachment | Forgejo HTTP 422. Check the fields and their formats. |
| Rate limit from test proxy | Forgejo HTTP 429. Wait for the rate limit to reset. |
| Outage from test proxy | Forgejo HTTP 503. Check Forgejo and verify any write before retrying. |

No failed action returned rows. The rejected attachment was absent in
Forgejo. After the browser checks, a scan of service logs, run data and
exported JSON found none of the fixture access tokens, job or runner tokens,
Actions secrets or OAuth client secrets. The suite removed the credentials,
containers, volumes and networks.

### Draft upgrade and examples

We saved a repository read with only v2.0.0 installed. It returned the same
repository on all four runs: before installing v3, with both versions
installed and v2 pinned, after reviewing and applying the upgrade to v3,
and after restoring v2. The same node remained in the draft.

We imported the [five example flows](https://github.com/wormation/plugin-forgejo/blob/v3.0.0/smoke.json)
and enabled their disabled writes only in the disposable installation.

| Flow | Result |
|---|---|
| Triage open issues | Two new comments, confirmed in Forgejo |
| Find my work | Two items including the **Add guide** pull request |
| Report a failed build | One issue, confirmed by reading it back |
| Use the latest release | One attachment named `example.txt` |
| Read a file | One binary with the expected SHA-256 |

### Transfer and paging limits

| Test | Requests | Observed result |
|---|---:|---|
| Raw and multipart uploads, 5,000,000 bytes each | 2 each | Source download and upload. Both stored checksums matched. |
| Same formats, 5,000,001 bytes each | 1 each | Source download only. No attachment stored. |
| Download, 67,108,864 bytes | 1 | Binary reference with matching SHA-256 |
| Download, 67,108,865 bytes | 1 | Failed without a partial result |
| 16 issues, one per page | 16 | Issues 16 through 1, each once in order |
| 17 issues, one per page | 16 | Stopped before page 17 without returning an incomplete list |

Each rejection left the worker able to read the current user. All eight
samples of the worker's cumulative cgroup memory peak were 304,697,344 bytes.
This measures the worker over its lifetime. The exact rejection messages were:

```text
node `upload` failed: item 0: repoCreateReleaseAttachment: Write outcome unknown. Check Forgejo before trying again.
node `download` failed: item 0: file: download failed or exceeds binary limit
node `pages` failed: item 0: issues: Request limit reached before page 17. Use a bounded Loop.
```

Separate [Rust tests](https://github.com/wormation/plugin-forgejo/blob/v3.0.0/src/lib.rs)
covered 2 MiB per JSON response, 16 MiB of serialized output and 100,000
items. The live paging tests exercised the request limit.

## Interface

From an empty canvas with both versions installed, the browser selected
v3, saved the connection and repository, and ran an issue list without
triggering a lookup. The sidebar and expanded inspector passed all 879
configurations each (1,758 layouts, 1,149 fields). We checked field order
and visible help against the installed definitions. Of the 1,149 fields,
964 have descriptions. We reviewed the remaining labels, options and
placeholders. Help explains semicolon-separated protection patterns such
as `docs/**;*.lock`, mirror intervals such as `8h` or `90m`, and which ID
to use for a milestone, label or key.

The pull request picker saved local number 3 for **Add guide** despite its
different database ID. Both inspectors selected a review comment by path
and decimal ID with one explicit request each. The saved ID survived a reload.
Changing repositories cleared a picked label after reopening the inspector
and preserved typed and mapped values. Revoking the grants blocked lookup;
the combined repository and manually entered pull request number still worked.

[Open pull request picker](../images/forgejo/2bde336293198c260696f5b5e8a2033ef5e43c38934f93acbba2c8f8bdd74880.webp) ·
[Successful review summary](../images/forgejo/2ee98368255e4aae96e0a5ffbc8311193125e503013ecdfd97786c632e73a05a.webp)

## Reproduce the checks

Use the [plugin's test bench at 80b5a2b](https://github.com/wormation/plugin-forgejo/tree/80b5a2b377fb5f1717408f2aec7e8584a8728c50/bench).
Follow its prerequisites and download the v2.0.0
and v3.0.0 release files from GitHub. Verify their hashes, then run
`bash bench/check-forgejo.sh . <v3-bundle> <v2-bundle>` in the plugin
checkout. The suite performs destructive writes against its own local
services. Keep the installation disposable and review the exported files
before sharing them.

The first release run rejected `userGetStopWatches` because a running
stopwatch advanced between requests. A separate reproduction showed 0
seconds before the node, 5 in its output and 5 in the next direct read.
Only `seconds` and `duration` changed. The [test correction](https://github.com/wormation/plugin-forgejo/pull/2)
checks every stable field against both direct reads and requires elapsed
seconds within their range. It changes no plugin code or release files.
The first run supplied no operation results for the rating.

## Known gaps

- The editor checks use automation and a review of the field definitions.
  No usability session with an unfamiliar participant took place for this release.
- Only the instance actor was checked on Forgejo 15.0.2. The full matrix
  targets 17.0.4. The runner fixtures use Forgejo's runner protocol to
  report controlled results without executing workflow commands.
- Upgrade the editor, server and every worker to 0.68.0 or later. A 0.67.1
  server rejects the four-parent review comment lookup.
- `POST /user/keys` requires authentication outside the plugin's token
  model. Remove personal key creation steps from a v2 draft and review
  downstream references before upgrading. Manage those keys in Forgejo
  account settings. See [draft upgrades](https://github.com/wormation/plugin-forgejo/blob/v3.0.0/README.md#draft-upgrades).
- The tag is signed. GitHub reported an unknown signing key at review time.
  The plugin bundle itself is unsigned.
