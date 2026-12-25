# Pelican Panel 0.4.0

Tested on 2026-12-25 in a fresh installation of the published Wormation v0.65.0
server, worker and Admin UI with PostgreSQL 18. Downloaded the unsigned
[v0.4.0 release](https://github.com/wormation/plugin-pelican/releases/tag/v0.4.0)
and compared its SHA-256 with GitHub before uploading it through the Wormation API:
`0ea3a017d58183759699b30d8b1062f2a8c9b111f562decbc4b9ee35dcf9f394`.
This was the first published release.

The [bench](../bench/README.md) ran Pelican Panel 1.0.1 with SQLite, synthetic
accounts and an in-memory mailer. The server and worker trusted the bench CA
and verified HTTPS. Only the bench subnet was allowed under Network access.
The [setup](../bench/pelican.php) seeded a server record without running Wings.

## Requested access

| Request | Purpose |
|---|---|
| Host of the selected connection | Both nodes call the configured Panel over HTTPS. No host is preset. |
| Application bearer key | Panel administration. Granted read/write for users and servers, read for nodes, allocations, eggs, roles, mounts, database hosts, server databases, plugins and webhooks. |
| Client bearer key | Account and server operations. A separate subuser could read allocation, schedule, database, file, backup and subuser lists and request a stop. No startup variable access. |
| HTTP, expressions and dependent choices | Make API requests, map input fields and restrict child lookups to the selected parent. |
| Application binary and multipart upload | Import Panel plugins. Wormation required these grants even for a list: without upload approval the run stopped with “missing binary-upload approval for this installation and kind”. |
| Client batch and paged reads | Process multiple inputs and follow list pages. |
| 13 Application and 12 Client lookups | Select resources and related records with the corresponding key. Results below. |

## Results

| Test | Result |
|---|---|
| **Test connection** | Both valid keys passed, including after recreating the Panel. An invalid key gave “plugin connection test returned HTTP 302” on both APIs. Swapping the keys gave HTTP 403 both ways. |
| Application: list and get nodes, eggs, roles and users | All eight reads passed. Each get matched the ID from the list. |
| Application: list users with two items per page and pagination metadata | Page 1 returned IDs 1 and 2. Page 2 returned ID 3. |
| Application: create, update and delete a user | Direct API reads confirmed the new username, its change and then HTTP 404. Delete returned `{"status":204,"success":true}`. |
| Client: get account, list servers and permissions | The account and all 44 individual permission names matched direct API reads. The subuser saw the one seeded server. |
| Client: get resources, then request Stop | The state was `missing`. Stop failed with “Pelican server.power: HTTP 500. Panel unavailable; check the target before repeating a write”. A direct Stop also returned 500. The message did not identify Wings. |

### Find a free allocation

Built the read part of the [example](https://github.com/wormation/plugin-pelican/blob/v0.4.0/README.md#three-example-flows)
in the editor with Playwright. **Node allocation → List** with **Only unassigned
allocations** returned ports 25565–25567 and excluded the assigned port 25568.
The final Edit Fields step kept the address, allocation ID and port.

In a second run, limited the list to one item, checked port 25565 and mapped
`{{ $json.id }}` to **Server → Create** with **Start on completion** off.
The run failed with “Pelican server.create: HTTP 500. Panel unavailable; check
the target before repeating a write”. After confirming that the port was free
and only the seeded server remained, repeated the request directly. Panel
returned HTTP 500 (`ConnectionException`) and again released the allocation.
Provisioning contacts Wings even when automatic start is off.

### Error messages

| Run | Message |
|---|---|
| Invalid Application key | “Pelican node.list: HTTP 401. Check the selected API type and key” |
| Client key on Application | “Pelican node.list: HTTP 403. Check key permissions, server membership and allowed IPs” |
| Unknown user | “Pelican user.get: HTTP 404. Check the ID, Pelican Panel URL and Panel version” |
| Bench proxy, HTTP 429 with Retry-After | “Pelican node.list: HTTP 429. Rate limited; wait before making another request (60 seconds)” |
| Bench proxy, HTTP 503 | “Pelican node.list: HTTP 503. Panel unavailable; check the target before repeating a write” |

Client account reads gave the same 401 and 403 hints with invalid and mismatched
keys. Direct requests with a wrong key reproduced the connection test's 302
with `Accept: */*` and the run's 401 with `Accept: application/json`.
No tested error, output, Wormation database dump or inspected service log
contained either API key. Both keys were revoked and returned 401 before teardown.

## Interface

The screenshots show the configured Application node and the completed read
in the editor. The node picker selected Riverside by name and saved ID 1.
All 25 lookups were exercised:

- **Application:** node, role, user, external user ID, egg ID and UUID,
  webhook type and event returned choices. Selecting the node returned four
  allocations with ports, including the assigned one. Mounts, plugins, database
  hosts and the selected server's databases returned empty lists.
- **Client:** server, subuser, allocation, schedule, the selected schedule's
  task and API key identifier returned choices. Backup, database and SSH
  fingerprint lists were empty. The file name, copy source and archive pickers
  reported “Unexpected service response. Enter a value manually.” The direct
  directory listing returned HTTP 500 without Wings.

## Known gaps

- **Deletion warning:** choose Application → User and open Operation. The
  `user.delete` action says **Delete plugin files**, and the confirmation says
  **Confirm: User · Delete plugin files per item**. It deletes the selected user.
- Application server and webhook IDs must be entered or mapped manually.
  Their list responses can contain sensitive data.
- The example could only complete through allocation selection. Successful
  provisioning, power, file operations, backup and restore need a Wings test.
  Only a subset of the 138 supported operations ran here.
- Results near the 2 MiB response limit and large uploads were not tested.
