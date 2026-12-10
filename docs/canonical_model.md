
# SpendOptix: Canonical Inventory Data Model

## 1. Objective and Problem Statement

SpendOptix receives inventory data from multiple sources, including direct publishers and third-party curation platforms.

The same publisher, app, or channel may appear under different names across these sources. The same inventory may also be included in multiple packages and offered at different CPMs.

If each source record is treated as a separate inventory item, the platform risks:
- Double-counting available impressions.
- Showing duplicate inventory in search results.
- Comparing inconsistent prices.
- Losing visibility into the original source of an offer.
- Making incorrect decisions about inventory availability.

### Objective

Design a canonical relational data model that gives every real inventory item a stable identity while preserving its source-specific offers, package relationships, pricing, and history.

The model should support multiple sources and packages without duplicating the underlying inventory.

## 2. Design Principles

1. **Single canonical identity:** Each actual app, channel, or inventory property should have one canonical inventory ID.
2. **Separate identity from commercial offers:** Inventory identity should not depend on CPM, impressions, or source.
3. **Many-to-many relationships:** One inventory item can belong to multiple packages, and one package can contain multiple inventory items.
4. **Source traceability:** Every source offer should retain its original source ID and raw attributes.
5. **Evidence-based matching:** Similar names alone should not trigger automatic merging.
6. **Human review:** Ambiguous identity matches and ownership changes require review.
7. **Historical tracking:** Price, availability, and source changes should be traceable over time.

## 3. Core Entities

| Entity | Description |
|---|---|
| Publisher | Company that owns or publishes the inventory |
| Inventory Item | Actual app, channel, or digital property |
| Inventory Alias | Alternate names and identifiers used by different sources |
| Package | Curated collection presented to planners |
| Package Inventory | Maps inventory items to packages |
| Source | Direct publisher or curation platform |
| Source Offer | Source-specific listing and commercial terms |
| Source Offer Inventory | Maps source offers to canonical inventory |
| Package Source Offer | Maps package listings to source offers |
| Ingestion Batch | Tracks imported source feeds |
| Deal | Buyer-specific deal activation record |

## 4. Entity Relationships

The following diagram represents the proposed relationships.

```mermaid
erDiagram
    PUBLISHER ||--o{ INVENTORY_ITEM : owns
    INVENTORY_ITEM ||--o{ INVENTORY_ALIAS : has
    INVENTORY_ITEM ||--o{ PACKAGE_INVENTORY : included_in
    PACKAGE ||--o{ PACKAGE_INVENTORY : contains

    SOURCE ||--o{ SOURCE_OFFER : publishes
    INGESTION_BATCH ||--o{ SOURCE_OFFER : imports

    SOURCE_OFFER ||--o{ SOURCE_OFFER_INVENTORY : describes
    INVENTORY_ITEM ||--o{ SOURCE_OFFER_INVENTORY : matched_to

    PACKAGE ||--o{ PACKAGE_SOURCE_OFFER : mapped_to
    SOURCE_OFFER ||--o{ PACKAGE_SOURCE_OFFER : represents

    PACKAGE ||--o{ DEAL : activated_as
    SOURCE_OFFER ||--o{ DEAL : activated_from
```

## 5. Proposed Database Schema

The model can be implemented using MySQL or PostgreSQL.

### 5.1 publishers

Stores canonical publisher information.

| Field | Type | Description |
|---|---|---|
| publisher_id | UUID / BIGINT (PK) | Internal publisher ID |
| canonical_name | VARCHAR | Standard publisher name |
| parent_publisher_id | FK, nullable | Parent company, if applicable |
| website_domain | VARCHAR | Official website domain |
| created_at | TIMESTAMP | Record creation time |
| updated_at | TIMESTAMP | Last update time |

### 5.2 inventory_items

Stores the canonical identity of each app, channel, or property.

| Field | Type | Description |
|---|---|---|
| inventory_id | UUID / BIGINT (PK) | Canonical inventory ID |
| publisher_id | FK | Owning publisher |
| canonical_name | VARCHAR | Standard inventory name |
| inventory_type | VARCHAR | App, channel, website, etc. |
| platform_type | VARCHAR | OTT, CTV, In-app, Web |
| bundle_id | VARCHAR, nullable | App package identifier |
| primary_domain | VARCHAR, nullable | Official domain |
| status | VARCHAR | Active, inactive, under review |
| created_at | TIMESTAMP | Record creation time |

### 5.3 inventory_aliases

Stores alternate names and identifiers.

| Field | Type | Description |
|---|---|---|
| alias_id | PK | Alias record ID |
| inventory_id | FK | Canonical inventory ID |
| source_id | FK | Source where alias was observed |
| alias_name | VARCHAR | Alternate inventory name |
| external_id | VARCHAR, nullable | Source-specific identifier |

### 5.4 packages

Stores canonical package information.

| Field | Type | Description |
|---|---|---|
| package_id | PK | Canonical package ID |
| canonical_name | VARCHAR | Package name |
| category | VARCHAR | OTT, CTV, News, Commerce, etc. |
| status | VARCHAR | Active, inactive |

### 5.5 package_inventory

Implements the many-to-many relationship between packages and inventory.

| Field | Type | Description |
|---|---|---|
| package_id | FK | Package ID |
| inventory_id | FK | Inventory ID |

Composite primary key: `(package_id, inventory_id)`.

### 5.6 sources

Stores information about data providers.

| Field | Type | Description |
|---|---|---|
| source_id | PK | Source ID |
| source_name | VARCHAR | Direct, CuratorA, CuratorB, etc. |
| source_type | VARCHAR | Publisher or curator |
| status | VARCHAR | Active or inactive |

### 5.7 ingestion_batches

Tracks each source data import.

| Field | Type | Description |
|---|---|---|
| batch_id | PK | Import batch ID |
| source_id | FK | Source ID |
| imported_at | TIMESTAMP | Import timestamp |
| file_name | VARCHAR | Original feed filename |
| status | VARCHAR | Success, failed, partial |

### 5.8 source_offers

Stores source-specific commercial information.

| Field | Type | Description |
|---|---|---|
| offer_id | PK | Internal offer ID |
| source_id | FK | Source providing the offer |
| batch_id | FK | Ingestion batch |
| external_offer_id | VARCHAR | Source's offer identifier |
| currency | VARCHAR | Original currency |
| floor_cpm | DECIMAL | Floor CPM |
| avg_cpm | DECIMAL, nullable | Average CPM |
| impressions | BIGINT | Estimated impressions |
| impression_period | VARCHAR | Daily, monthly, etc. |
| geo | JSON / TEXT | Original geographic targeting |
| language | JSON / TEXT | Original language coverage |
| format | VARCHAR | Ad format |
| last_updated | TIMESTAMP | Source update date |

Unique constraint: `(source_id, external_offer_id)` where the source provides a stable offer ID.

If a source does not provide a stable offer ID, use an internal offer ID and a documented fallback matching strategy.

### 5.9 source_offer_inventory

Connects source offers to canonical inventory.

| Field | Type | Description |
|---|---|---|
| offer_id | FK | Source offer |
| inventory_id | FK | Canonical inventory |
| match_status | VARCHAR | Confirmed, pending, rejected |
| match_confidence | DECIMAL | Matching confidence |
| reviewed_by | VARCHAR, nullable | Reviewer |
| reviewed_at | TIMESTAMP, nullable | Review timestamp |

### 5.10 package_source_offers

Connects package listings to the source offers they contain.

| Field | Type | Description |
|---|---|---|
| package_id | FK | Canonical package |
| offer_id | FK | Source offer |

Composite primary key: `(package_id, offer_id)`.

### 5.11 deals

Tracks buyer-specific activation.

| Field | Type | Description |
|---|---|---|
| deal_id | PK | Internal deal ID |
| package_id | FK | Package selected |
| offer_id | FK | Offer used for activation |
| buyer_id | VARCHAR | Buyer identifier |
| dsp | VARCHAR | Activation platform, e.g. DV360 |
| external_deal_id | VARCHAR | Deal ID from activation platform |
| status | VARCHAR | Requested, active, paused, completed |

## 6. How the Model Prevents Double-Counting

Example: ZEE5 appears in three packages and is supplied by two curators.

The system should maintain:

- One canonical publisher record for Zee Entertainment.
- One canonical inventory record for ZEE5.
- Multiple source offers representing the different source listings.
- Multiple package-to-inventory relationships.
- Separate package-to-source-offer mappings.

The system must not create a new canonical ZEE5 inventory record for every source or package.

This allows SpendOptix to:
- Show ZEE5 across different packages.
- Compare source-specific CPM and availability.
- Track where each offer originated.
- Count the underlying canonical inventory once.

**Important:** Impressions from multiple source offers should not automatically be summed. They may represent overlapping supply. Reach and volume aggregation require overlap information or a verified deduplication method.

## 7. Publisher and Inventory Matching Strategy

Names alone are not sufficient to determine whether two records represent the same inventory.

The matching process should prioritize stable identifiers and verified ownership information.

### Matching signals

| Signal | Example | Strength |
|---|---|---|
| App bundle ID | Android application identifier | Very strong |
| Store listing ID | Play Store or App Store ID | Very strong |
| Official domain | Publisher or app domain | Strong |
| External seller/publisher ID | Identifier from a source or sellers.json | Strong after validation |
| Official publisher confirmation | Publisher's website | Strong |
| Normalized name | ZEE5 vs Zee5 | Weak |
| Parent company | Sun TV Network | Supporting signal only |

### Matching workflow

1. Ingest the original source record.
2. Normalize casing, whitespace, and common name variations.
3. Compare stable identifiers such as bundle ID and store listing ID.
4. Compare official domains and publisher information.
5. Generate a match candidate and confidence score.
6. Automatically link only when strong, consistent evidence exists.
7. Send ambiguous cases for human review.
8. Store the decision, evidence, reviewer, and timestamp.

### Cases requiring human review

- Similar names with different app identifiers.
- Publisher ownership or brand changes.
- Conflicting language, platform, or geography attributes.
- Sun TV versus Sun NXT: different products despite sharing a parent company.
- JioCinema versus JioHotstar: verify the current and historical identity relationship before merging.
- ZEE5 versus Zee5: verify identity and resolve conflicting language coverage.

A rejected match should remain recorded for auditability.

## 8. Data Quality Dashboard Metrics

The following are proposed operating targets, not measured results from the sample dataset.

| Metric | Definition | Target |
|---|---|---|
| Package field completeness | Percentage of active packages with all mandatory, sourced fields | 100% |
| Alias duplicate rate | Confirmed duplicate inventory records divided by canonical inventory records | Below 2% |
| Data freshness | Percentage of active offers updated within the last 30 days | At least 95% |
| Inventory identity coverage | Percentage of source offers linked to a canonical inventory ID | At least 98% |
| Pricing validity | Percentage of active offers with valid currency and CPM fields and no unresolved pricing contradictions | 100% |

Offers that fail a critical check should be held from planner-facing discovery until verified.

## 9. Implementation Considerations

- Use generated internal IDs rather than names as primary keys.
- Enforce foreign-key constraints.
- Preserve original source values for traceability.
- Keep source-specific CPM, currency, and impressions separate from canonical inventory attributes.
- Store historical offer observations instead of overwriting all previous values.
- Do not merge records solely because their names look similar.
- Avoid summing impressions across sources without checking supply overlap.
- Record human-review decisions and matching evidence.

## 10. Conclusion

The proposed canonical model separates publisher identity, actual inventory, package membership, source offers, and buyer-specific deals.

This gives SpendOptix a foundation for reliable inventory discovery, cross-source comparison, deduplication, and future integration with additional curation platforms.
