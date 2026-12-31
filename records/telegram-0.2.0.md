# telegram v0.2.0

[Release](https://github.com/wormation/plugin-telegram/releases/tag/v0.2.0) · 2026-12-31 · Wormation 0.79.0 · Full test

Tester:

    Christian Münch

SHA-256: `b6f69bbdb8791f142b4dce17fc77b973dc45e23a0319476f57b40174149e24b9`

## Requested access

Hosts:

    api.telegram.org


Credentials:

    Telegram Bot


Permissions:

    batch
    expressions
    http
    http-body-10m


## Results

### tested-release

Status: done

    he published release passed the test checklist

### least-access

Status: done

    The published manifest requests only api.telegram.org and one package Telegram Bot credential. The host inserts its token into the fixed POST sendMessage path. The node uses batch and expressions to render a JSON payload per input, HTTP to send it and http-body-10m for the documented 10 MiB body limit. No OAuth scopes, lookups or additional providers are requested.

<https://github.com/wormation/plugin-telegram/blob/v0.2.0/manifest.toml>

### setup-docs

Status: done

    On a fresh stock Wormation v0.79.0 instance, the uploaded component matched the published bundle and started disabled. Following the README, the reviewer approved api.telegram.org and the package Telegram Bot credential, connected a dedicated bot and confirmed delivery in a private test chat. The README covers JSON input, retry risks, output limits and changes to receipt paths.

<https://github.com/wormation/plugin-telegram/blob/v0.2.0/README.md#telegram-for-wormation>

### maintainer

Status: done

    The catalog names Christian Münch as the maintainer for issues and releases of plugins in the Wormation organization.

<https://github.com/wormation/plugin-catalog/blob/main/docs/maintainers.md>

### automated-tests

Status: done

<https://github.com/wormation/plugin-telegram/actions/runs/50565679153>

### clear-errors

Status: todo

    Simulated JSON errors showed 401, 429 with retry_after and 503. The synthetic token was absent from errors and inspected logs. An HTML 503 reported only “response is not valid JSON”. Explain outage recovery and how to avoid duplicate sends.

### paging

Status: exempt

    The only operation, sendMessage, returns a single receipt per request. There is no paginated read.

### safe-upgrades

Status: done

    A saved v0.1.0 send node delivered a message. After upgrading the same node through Wormation’s upgrade review and rebinding the bot credential, v0.2.0 delivered the next message. Restoring the previous revision restored the v0.1.0 pin without replaying the send. The default receipt path changed from body.result.message_id to result.message_id. Existing downstream mappings need adjustment or Raw data (full response), which preserved the previous path in a separate simulated check.

<https://github.com/wormation/plugin-telegram/blob/v0.2.0/README.md#upgrading-from-010>

### pickers

Status: exempt

    Telegram’s Bot API has no method to list all chats available to a bot. Supply chat_id in the JSON payload or map it from an input item.

### field-help

Status: todo

    The editor offers generic expression help. Add a JSON example with chat_id and text, explain the fixed API base URL and show how Raw data changes the receipt path.

### example-flow

Status: done

    Imported the tagged smoke.json on stock Wormation v0.79.0 and connected a dedicated Telegram Bot credential. The example delivered one message and then three ordered messages. Its receipt step mapped every returned result.message_id to the matching messageId. The reviewer confirmed delivery in the private chat.

<https://github.com/wormation/plugin-telegram/blob/v0.2.0/smoke.json>

### troubleshooting

Status: todo

    The README warns about duplicate sends and explains receipt migration. Add concrete fixes for 401 Unauthorized, chat not found, 429 retry_after and service outages.

### screenshots

Status: todo

    Provide two current, privacy-reviewed views: the open Telegram node with demo input and a completed run showing the receipt. Hide bot details and real chat identifiers.

### all-operations

Status: done

    The only operation, sendMessage, delivered five messages on v0.2.0: one after upgrade, one from the example and three from a batch. Together with the preceding v0.1.0 send, six receipts had distinct increasing message IDs and matched the intended chat and text. The reviewer saw all six messages exactly once in order. An invalid chat returned HTTP 400 “chat not found”. The bot token was absent from inspected responses and worker and server logs.

### current-sdk

Status: todo

    The release uses an older plugin SDK than v0.13.0.

### memory-limits

Status: done

    On stock Wormation v0.79.0 with the published component and synthetic HTTPS replies, the node accepted 10 MiB per response, 16 MiB of serialized output across two items and 100,000 rows. One extra byte at either byte limit or one extra row produced an explicit limit error. The worker stayed online. Run status and counts confirmed success; the inspection client’s separate 4 MiB limit prevented displaying an approximately 8 MiB item.

<https://github.com/wormation/plugin-telegram/blob/v0.2.0/src/lib.rs#L7-L31>

## Test notes


## Known gaps

clear-errors:

    Simulated JSON errors showed 401, 429 with retry_after and 503. The synthetic token was absent from errors and inspected logs. An HTML 503 reported only “response is not valid JSON”. Explain outage recovery and how to avoid duplicate sends.


field-help:

    The editor offers generic expression help. Add a JSON example with chat_id and text, explain the fixed API base URL and show how Raw data changes the receipt path.


troubleshooting:

    The README warns about duplicate sends and explains receipt migration. Add concrete fixes for 401 Unauthorized, chat not found, 429 retry_after and service outages.


screenshots:

    Provide two current, privacy-reviewed views: the open Telegram node with demo input and a completed run showing the receipt. Hide bot details and real chat identifiers.


current-sdk:

    The release uses an older plugin SDK than v0.13.0.


