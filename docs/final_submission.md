# SpendOptix: Inventory Data Quality & Product Proposal

**Role:** Junior Product Manager (Builder)  
**Candidate:** Vaidya Dandriyal  
**Date:** 10 December 2026

## 1. Executive Summary

The supplied inventory dataset contains 16 records from three sources. The audit identified issues involving potential duplicate inventory, inconsistent pricing and impression periods, platform classification, geography, language, freshness, and missing commercial fields.

I built a Python-based audit and cleaning workflow, a heuristic matching proof of concept (POC), and a proposed canonical inventory model.

My central recommendation is to establish a trustworthy, source-backed inventory master before expanding discovery, package recommendations, or platform integrations.

The approach is conservative: preserve source records, normalise only where safe, and route uncertain matches or attributes for verification instead of silently correcting them.

## 2. Data Diagnosis and Cleaning

The audit generated 27 issue findings across 16 records. Some findings represent separate checks on the same record or candidate pair, so this count should not be interpreted as 27 independent business problems.

The five highest-priority risks are:

1. **Potential duplicate inventory:** Can inflate reach and availability estimates.
2. **Platform and format mismatches:** Can cause buyers to select unsuitable inventory.
3. **Zero estimated impressions:** May indicate unavailable or non-deliverable inventory.
4. **Currency inconsistency:** Makes CPM comparisons unreliable.
5. **Pricing anomalies:** Create uncertainty around deal feasibility.

Other issues include missing geography and CPM fields, inconsistent language coverage, stale records, and inconsistent geography formats.

**Cleaning decisions:**

- Retained all 16 source records.
- Preserved original values and added normalised fields.
- Flagged potential duplicate pairs without automatically merging them.
- Kept USD values unconverted without a documented FX rate and date.
- Converted daily impressions into a clearly labelled 30-day estimate while preserving the original value and period.
- Blocked records with unresolved availability or platform/format mismatches from planner-facing use.

The resulting dataset assigns records one of three statuses:

- **Clean:** No issues detected by the implemented checks.
- **Needs Review:** Potential issues or unverified attributes require investigation.
- **Blocked:** The record should not be exposed to planners until critical availability or platform classification concerns are resolved.

## 3. Canonical Inventory Model

I propose separating inventory identity from commercial offers and package membership.

**Core entities:**

- **Publisher:** The organisation that owns or operates the inventory.
- **Inventory Item:** A canonical app, channel, or property.
- **Inventory Alias:** Alternative names and identifiers used by different sources.
- **Package:** A planner-facing grouping of inventory.
- **Source:** The curator or direct provider supplying data.
- **Source Offer:** Source-specific pricing, impressions, currency, and availability.
- **Ingestion Batch:** The record of when and how source data was imported.
- **Deal:** The buyer-specific activation record.

Junction entities such as Package Inventory, Source Offer Inventory, and Package Source Offers support many-to-many relationships while preserving source-level provenance.

Many-to-many relationships allow one inventory item to appear in multiple packages and be represented by multiple source offers.

For example, one canonical ZEE5 inventory item can have offers from multiple sources without creating multiple canonical inventory records. Source-level impressions should not automatically be added together because different offers may represent overlapping supply.

**Matching approach**

The matching POC uses normalised publisher and inventory names, along with an explicit alias registry. It generated three candidate pairs:

- JioCinema / JioHotstar
- News18 Tamil Nadu / News18 TamilNadu
- ZEE5 / Zee5

The POC does not merge records automatically. Its scores are heuristic prioritisation signals, not probabilities.

Production matching should prioritise stable app or bundle IDs, store listing IDs, official domains, publisher identifiers, and verified ownership information. Ambiguous cases should go through human review with evidence and an audit trail.

**Proposed quality gates**

| Metric | Proposed threshold |
|---|---|
| Mandatory package field completeness | 100% |
| Alias duplicate rate | Below 2% |
| Active offer freshness | At least 95% updated within 30 days |
| Inventory identity coverage | At least 98% |
| Active offer pricing validity | 100% |

These are proposed operational targets, not measured results from the sample.

## 4. Public Publisher Verification

I reviewed ZEE5, Network18, Sun TV Network, and Swiggy using public app listings, publisher websites, and available seller-file evidence.

**Key findings:**

- **ZEE5:** Its app listing and terms identify Z5X Global FZ-LLC as its operating entity. Its two sample records are potential duplicates requiring identifier-level verification.
- **Network18:** Its annual report confirms News18 Tamil Nadu as a regional television channel. The sample does not establish the exact CTV delivery environment.
- **Sun TV Network:** Sun TV and Sun NXT are distinct products under the same publisher: a television channel and an OTT application.
- **Swiggy:** Its app listing identifies Swiggy Limited as developer. A third-party crawl reported a Google DIRECT seller account, but the seller ID and its relevance to the sample inventory still require independent validation.

Public evidence can establish publisher or app identity, but it does not independently establish that a particular inventory item is available through a specific SSP, exchange, or deal path.

Seller verification remains incomplete. I have not treated publisher identity confirmation as proof of authorised SSP access. The next step is to validate official ads.txt/app-ads.txt declarations against sellers.json and obtain inventory-specific confirmation from publisher ad-operations teams.

## 5. Product Thinking

For the query **"Tamil news on CTV in Chennai, under ₹150 CPM"**, I would apply strict filters for language, category, platform, geography, and floor CPM.

**Primary sample-data match:**

- **News18 Tamil Nadu, row 6:** Floor CPM of ₹130, Tamil language, and Chennai geography. Its CTV classification still requires publisher-side verification.

**Conditional candidate:**

- **News18 TamilNadu, row 7:** Floor CPM of ₹135. It requires duplicate verification and confirmation that Tamil Nadu targeting includes Chennai.

Polimer News should not qualify without language verification. Sun TV and Sun NXT should not be included as confirmed matches because their product type or delivery environment does not meet the query's requirements as supplied.

Important missing fields include verified genre, app/channel identifiers, device-level delivery support, city-level targeting, availability, seller authorisation, and evidence timestamps.

**First feature to build:** A trustworthy inventory discovery and comparison experience with filters for platform, format, language, geography, and CPM. Each result should show its source, last-verified date, data completeness, and unresolved warnings.

**Success measures:**

- A planner can find and shortlist suitable inventory in under two minutes.
- Five agency planners can use the console without a walkthrough.
- Every listed package has complete, sourced mandatory fields.
- Duplicate and misclassified inventory rates decline.

## 6. Delivery and Next Steps

The repository includes the raw dataset, cleaned dataset, issue findings, Python scripts, canonical model proposal, matching POC, publisher verification, and product thinking.

**Recommended implementation sequence:**

1. Establish canonical publisher and inventory identifiers.
2. Verify source ownership and authorised seller relationships.
3. Introduce freshness and completeness checks at ingestion.
4. Expose only verified, planner-ready inventory through discovery.
5. Add comparison, shortlist, and deal-request workflows.

The guiding principle is simple: make inventory trustworthy before making it easier to buy.

## 7. AI Usage and Manual Verification

AI assistance was used during the assignment for:

- Reviewing the data-quality approach and identifying potential edge cases.
- Refining the canonical inventory model and matching strategy.
- Structuring documentation and improving clarity.
- Reviewing Python implementation logic and identifying potential issues.

**Manually reviewed:**

- The sample inventory dataset.
- Generated audit and matching outputs.
- Cleaning decisions and assumptions.
- The distinction between confirmed public information and unresolved verification questions.

AI-generated suggestions were treated as recommendations, not authoritative evidence. Unverified assumptions and incomplete seller information have been explicitly documented.

---

## Appendix

Detailed issue findings, cleaning assumptions, schema definitions, matching methodology, publisher evidence, and supporting code are provided separately in the repository.
