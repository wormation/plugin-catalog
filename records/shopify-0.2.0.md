# shopify v0.2.0

[Release](https://github.com/wormation/plugin-shopify/releases/tag/v0.2.0) · 2026-12-31 · Wormation 0.79.0 · Full test

Tester:

    Christian Münch

SHA-256: `67086337479c188ba95974957ae0215e8c2b252514fffb931872c35612ee2f83`

## Requested access

Hosts:

    the address in the selected credential


Credentials:

    Shopify Admin
    Shopify Storefront


Permissions:

    batch
    choices:application_charge_id
    choices:article_id
    choices:article_metafield_id
    choices:assetKey
    choices:blog_id
    choices:blog_metafield_id
    choices:collect_id
    choices:collection_id
    choices:collection_metafield_id
    choices:comment_id
    choices:country_id
    choices:custom_collection_id
    choices:customer_id
    choices:customer_metafield_id
    choices:discount_code_id
    choices:draft_order_id
    choices:event_id
    choices:fulfillment_id
    choices:fulfillment_order_id
    choices:fulfillment_service_id
    choices:inventoryLocation
    choices:inventory_item_id
    choices:location_id
    choices:orderCustomer
    choices:orderId
    choices:order_id
    choices:order_metafield_id
    choices:page_id
    choices:page_metafield_id
    choices:parentTxn
    choices:picker_article_id
    choices:picker_blog_id
    choices:picker_fulfillment_id
    choices:picker_order_id
    choices:picker_product_id
    choices:picker_variant_id
    choices:price_rule_id
    choices:productId
    choices:product_id
    choices:product_image_id
    choices:product_metafield_id
    choices:province_id
    choices:recurring_application_charge_id
    choices:redirect_id
    choices:refund_id
    choices:script_tag_id
    choices:shop_metafield_id
    choices:smart_collection_id
    choices:subscriptionId
    choices:theme_id
    choices:transaction_id
    choices:usage_charge_id
    choices:user_id
    choices:variant_id
    choices:variant_metafield_id
    choices:webhook_id
    dependent-choices
    expressions
    http
    paged-reads


## Results

### tested-release

Status: done

    The published release passed the test checklist

### least-access

Status: done

    HTTP requests use the shop URL from the selected connection. The Admin credential covers 16 Admin node kinds; only the Storefront node uses the public Storefront token. No fixed third-party host is requested. Batch and expressions map inputs, dependent choices filter operations, and paged reads fetch list pages. The operation table maps Shopify scope requirements and 71 optional GET lookups to specific fields. Grant only the scopes and lookups needed by the flow.

<https://github.com/wormation/plugin-shopify/blob/v0.2.0/OPERATIONS.md#editor-lookups>

### setup-docs

Status: done

    The setup guide covers installation, protocol activation, the HTTPS shop root, separate Admin and Storefront tokens, connection checks, scope selection and token rotation. It explains legacy REST restrictions and the limits on private Storefront credentials and OAuth renewal.

<https://github.com/wormation/plugin-shopify/blob/v0.2.0/README.md#set-up-a-connection>

### maintainer

Status: done

    The catalog maintainer list covers all plugins in the Wormation organization, including wormation/plugin-shopify. Report issues in the plugin repository.

<https://github.com/wormation/plugin-catalog/blob/main/docs/maintainers.md>

### automated-tests

Status: done

<https://github.com/wormation/plugin-shopify/actions/runs/52111946138>

### clear-errors

Status: done

    With controlled HTTPS responses on Wormation 0.79.0, Product → Get reported the status and a recovery step: 401 — check the shop and rotate expired tokens; 429 — reduce batch size; 503 — check whether a write took effect before retrying. A marker in the error body was absent from the returned errors and server and worker logs.

<https://github.com/wormation/plugin-shopify/blob/v0.2.0/src/reply.rs#L57-L79>

### paging

Status: done

    REST lists default to one page of 25 where supported. Max pages allows 1–10 pages, with up to 250 records per page subject to endpoint limits. For GraphQL, copy pageInfo.endCursor from the full response into After cursor. The scripted two-page case checks distinct rows in normal and raw output.

<https://github.com/wormation/plugin-shopify/blob/v0.2.0/README.md#results-and-errors>

### safe-upgrades

Status: done

    On Wormation 0.71.0 with controlled HTTPS responses, saved Product → Get and Variant by ID → Get nodes ran on v0.1.0, after draft upgrade to v0.2.0 and after restore. The upgrade review reported Ready. With the matching connection selected, each node returned the same ID and title at all three stages. Review the additional optional picker grants.

<https://github.com/wormation/plugin-shopify/blob/v0.2.0/README.md#upgrade-from-010>

### pickers

Status: todo

    Storefront product search requires GraphQL POST, so the GET-only picker cannot list those products. Use Get by handle or map the ID from List. Full connected-account coverage of all 71 lookup declarations is outstanding.

### field-help

Status: done

    In Shopify Catalog, Product → Get marks Product ID as required and explains how to select or enter it. Variant by ID separates the optional product filter from the required variant ID. The forms also give examples for product handles, GraphQL IDs and cursors, and show paging defaults and limits.

<https://github.com/wormation/plugin-shopify/blob/v0.2.0/tools/generate.py#L298-L336>

### example-flow

Status: todo

    The v0.2.0 README describes example flows, but the tag contains no importable example. Supply and run an example with this version and record its output.

### troubleshooting

Status: done

    The guide maps authentication, scope, missing ID, validation and throttling errors to corrective steps. It explains how to reduce large replies and how to reconcile a write in Shopify before retrying after a timeout.

<https://github.com/wormation/plugin-shopify/blob/v0.2.0/README.md#results-and-errors>

### screenshots

Status: todo

    Attach the two v0.2.0 demo views showing the open Product ID picker and the successful Product → Get output, then confirm the images in the review.

### all-operations

Status: todo

    The 753 scripted cases use simulated responses. Live results for all offered Admin REST, GraphQL, Storefront and webhook operations, including verification of write effects, are still missing for v0.2.0.

### current-sdk

Status: todo

    The release uses an older plugin SDK than v0.13.0.

### memory-limits

Status: done

    On Wormation 0.79.0, a controlled HTTPS Product → Get response of 2,097,152 bytes (JSON with a 1,200,000-character description and trailing whitespace) returned the full description. At 2,097,153 bytes the node failed with a message identifying the 2 MiB response limit. A subsequent normal read succeeded.

<https://github.com/wormation/plugin-shopify/blob/v0.2.0/README.md#results-and-errors>

## Test notes


## Known gaps

pickers:

    Storefront product search requires GraphQL POST, so the GET-only picker cannot list those products. Use Get by handle or map the ID from List. Full connected-account coverage of all 71 lookup declarations is outstanding.


example-flow:

    The v0.2.0 README describes example flows, but the tag contains no importable example. Supply and run an example with this version and record its output.


screenshots:

    Attach the two v0.2.0 demo views showing the open Product ID picker and the successful Product → Get output, then confirm the images in the review.


all-operations:

    The 753 scripted cases use simulated responses. Live results for all offered Admin REST, GraphQL, Storefront and webhook operations, including verification of write effects, are still missing for v0.2.0.


current-sdk:

    The release uses an older plugin SDK than v0.13.0.


