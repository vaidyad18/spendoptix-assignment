# SpendOptix: Inventory Data Quality & Product Proposal

**Role:** Junior Product Manager (Builder)  
**Candidate:** Vaidya Dandriyal  
**Date:** 10 December 2026

## 1. Executive Summary

I audited 16 inventory records and built Python workflows for data-quality checks, cleaning, and potential duplicate detection. My recommendation is to establish a source-backed canonical inventory model and verify supply before exposing it to buyers.

## 2. Data Diagnosis and Cleaning

The audit generated **27 findings across 16 records**. Multiple findings can relate to the same record or candidate pair, so these are not 27 independent business problems.

**Five highest-priority risks:**

1. **Potential duplicates:** May inflate reach and availability estimates.
2. **Platform and format mismatches:** Can result in unsuitable inventory selection.
3. **Zero impressions:** May indicate unavailable or non-deliverable inventory.
4. **Currency inconsistency:** Makes CPM comparisons unreliable.
5. **Pricing anomalies:** Create uncertainty around deal feasibility.

Other findings include missing geography and CPM values, language conflicts, stale records, and inconsistent geography formats.

**Cleaning decisions:** All 16 records were retained. Original values were preserved alongside normalised fields. Potential duplicates were flagged, not merged. USD values were not converted without a documented exchange rate and date. Daily impressions were converted into an estimated 30-day monthly value while retaining the original period.

Records receive one of three statuses:

- **Clean:** No implemented checks triggered.
- **Needs Review:** Issues require investigation.
- **Blocked:** Critical availability or platform concerns remain unresolved.

## 3. Canonical Inventory Model

The model separates publishers, inventory items, packages, sources, source offers, and deals. Junction tables support many-to-many relationships.

One canonical inventory item can appear in multiple packages and have offers from multiple sources. Source-specific pricing and impressions remain attached to offers, preventing accidental aggregation of overlapping supply.

**Matching POC:** The script generated three candidate pairs:

- JioCinema / JioHotstar
- News18 Tamil Nadu / News18 TamilNadu
- ZEE5 / Zee5

It uses normalised names and an alias registry. Scores are heuristic prioritisation signals, not match probabilities. No records are automatically merged.

Production matching should prioritise stable app or bundle IDs, store listing IDs, official domains, publisher identifiers, and verified ownership. Ambiguous matches require human review and an evidence trail.

**Proposed quality gates**

| Metric | Target |
|---|---:|
| Mandatory package field completeness | 100% |
| Alias duplicate rate | Below 2% |
| Active offer freshness | 95% within 30 days |
| Inventory identity coverage | At least 98% |
| Active offer pricing validity | 100% |

These are proposed targets, not measured results from the sample.

## 4. Public Publisher Verification

I reviewed **ZEE5, Network18, Sun TV Network, and Swiggy** using public app listings, publisher websites, and available seller-file evidence.

- **ZEE5:** Public app and terms information identifies Z5X Global FZ-LLC as the operating entity. The sample records are potential duplicates with conflicting language coverage.
- **Network18:** Its annual report identifies News18 Tamil Nadu as a regional television channel. The sample does not establish the exact CTV delivery environment.
- **Sun TV Network:** Sun TV and Sun NXT are distinct products: a television channel and an OTT application.
- **Swiggy:** Its app listing identifies Swiggy Limited as developer. A third-party monitor reports a Google DIRECT seller account, checked on 6 December 2026. The seller ID and its relevance to the sample inventory still require independent validation.

Seller authorisation remains unverified for the sample inventory. The next step is to validate official ads.txt/app-ads.txt declarations against sellers.json and confirm supply paths with publisher ad-operations teams.

## 5. Product Thinking

For **"Tamil news on CTV in Chennai, under ₹150 CPM"**, I would filter by language, category, platform, geography, and floor CPM strictly below ₹150.

| Rank | Inventory | Floor CPM | Decision |
|---|---|---:|---|
| 1 | News18 Tamil Nadu (Row 6) | ₹130 | Sample-data match, subject to CTV verification |
| 2 | News18 TamilNadu (Row 7) | ₹135 | Conditional: resolve duplicate identity and confirm Chennai targeting |

Important missing fields include verified genre, stable app/channel identifiers, device-level delivery support, city-level targeting, availability, seller authorisation, and evidence timestamps.

**First feature:** A trustworthy inventory discovery and shortlist experience with filters for platform, format, language, geography, and CPM. Each result should show its source, last-verified date, completeness, and unresolved warnings.

**Success measures:**
- Shortlisting in under two minutes.
- Five agency planners using the console without a walkthrough.
- Complete, sourced mandatory fields for every listed package.
- Declining duplicate and misclassification rates.

## 6. AI Usage and Manual Verification

AI assistance was used to review data-quality logic, explore edge cases, refine the canonical model and matching approach, and improve documentation. I manually reviewed the dataset, generated audit and matching outputs, cleaning decisions, and the distinction between supported public findings and unresolved verification questions.

---

**Appendix:** Detailed issue findings, cleaning assumptions, schema definitions, matching methodology, publisher evidence, and supporting code are provided separately in the repository.
