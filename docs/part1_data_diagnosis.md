# Part 1: Data Diagnosis

## 1. Objective

The objective of this analysis is to assess the quality and reliability of the supplied inventory dataset before it is used for campaign planning, package creation, or deal activation.

The audit identified issues across inventory identity, pricing, platform classification, geography, language, availability, freshness, and data completeness.

The analysis preserves all 16 original records. No records have been deleted, and potential duplicates have not been automatically merged.

## 2. Key Data Quality Issues

| Issue | Affected rows | Why it matters | Recommended correction |
|---|---|---|---|
| Potential duplicate inventory | 1–2, 6–7, 12–13 | The same inventory may appear under different names or sources, causing double-counting and misleading reach estimates. | Verify using stable app, channel, publisher, and store identifiers. Link confirmed records to one canonical inventory item while retaining separate source offers. |
| Currency inconsistency | 2 | Row 2 uses USD while the remaining records use INR. CPM comparisons become misleading without currency normalization. | Preserve the original currency. Convert using a documented FX rate and conversion date before comparing prices. |
| Impression-period inconsistency | 3 | Row 3 reports 1.1 million impressions daily, while other records use monthly figures. | Retain the raw value and period. A 30-day estimate is 33 million impressions, but it must be labelled as an estimate and verified with the source. |
| Pricing anomaly | 5 | The floor CPM of ₹120 is higher than the average CPM of ₹95. This may indicate incorrect data or inconsistent pricing definitions. | Confirm the meaning, reporting period, and source of both values. Do not automatically change either value. |
| Language inconsistency | 5, 12–13 | Polimer News is listed as Telugu despite its Tamil Nadu context. ZEE5 records also contain conflicting language coverage. | Verify language availability using official publisher or app information. Store multiple supported languages separately where applicable. |
| Platform mismatch | 8, 11 | Swiggy is classified as CTV, while GQ India's CTV record uses a 300x250 display format. These classifications may lead to incorrect buyer targeting. | Confirm the actual device, app environment, and ad format. Block records from planner-facing results until verified. |
| Missing geography | 8 | Without geography, planners cannot reliably determine whether the inventory meets campaign targeting requirements. | Obtain the supported targeting geography from the publisher or source. Do not infer it. |
| Inconsistent geography taxonomy | 1–4, 6–7, 10, 14, 16 | Values mix country codes, cities, states, regions, and broad labels such as Metro. This makes filtering and matching unreliable. | Adopt a standard geography hierarchy with country, state, city, and region fields. Preserve the original source value for traceability. |
| Missing commercial data | 13 | Row 13 has no average CPM, limiting price comparison and package evaluation. | Request the missing value or explicitly mark it unavailable. Do not estimate it from another source offer. |
| Zero estimated impressions | 15 | A record with zero estimated impressions may not represent currently available or deliverable inventory. | Confirm availability and reporting period. Keep it out of sellable inventory until validated. |
| Stale records | 1, 10 | Row 1 was last updated on 2 November 2025 and row 10 on 30 August 2026. Stale data can make pricing and availability unreliable. | Introduce source-specific freshness rules and request refreshed data before activating stale offers. |
| Product identity ambiguity | 3–4 | Sun TV and Sun NXT belong to the same parent publisher but represent different products: a linear TV channel and an OTT service. | Maintain separate canonical inventory records under the same publisher. |
| Brand-safety consideration | 10 | Tinder appears in a Youth Pack. Its inclusion requires appropriate age eligibility and campaign suitability controls. | Verify audience eligibility and apply age and brand-safety restrictions before making the package available. |

### Additional completeness gaps

The dataset also lacks several fields that would improve inventory discovery and verification:

- Stable publisher, app, channel, and store identifiers.
- Official app or inventory domain.
- Standardised content category or genre.
- Supported devices and delivery environments.
- Inventory availability and verification status.
- Source evidence and last-verified timestamp.
- Impression measurement methodology and reporting window.
- Authorised supply-path and seller information.

These should be added to the canonical data model rather than filled using unsupported assumptions.

## 3. Top Five Issues by Business Impact

The following prioritisation considers the risk to buyer decisions, inventory reliability, and commercial execution.

| Priority | Issue | Business impact |
|---|---|---|
| 1 | Potential duplicate inventory | Can inflate available inventory and estimated reach, resulting in inaccurate planning and possible double-counting. |
| 2 | Platform and format mismatches | Can cause buyers to select inventory that does not meet their intended device or campaign requirements. |
| 3 | Zero estimated impressions | May result in unavailable or non-deliverable inventory being presented as sellable. |
| 4 | Currency inconsistency | Makes CPM comparisons unreliable and can lead to incorrect budget decisions. |
| 5 | Pricing anomaly | A floor CPM higher than the average CPM creates uncertainty about the actual buying price and deal feasibility. |

Freshness, missing fields, language conflicts, geography inconsistencies, and brand safety are also important. They should be addressed as part of the data-quality workflow, even though they are not in the top five immediate priorities.

## 4. Cleaning Decisions and Assumptions

The cleaning process follows a conservative approach: standardise what can be standardised safely, preserve original values, and flag uncertain records for review.

1. **No destructive changes:** All 16 original rows are retained. Raw fields remain available for comparison.
2. **Potential duplicates:** Rows 1–2, 6–7, and 12–13 are flagged as candidate matches. They are not merged without identifier-level verification.
3. **Currency:** INR values are copied into normalised INR fields. The USD record remains unconverted because no FX rate and conversion date were supplied.
4. **Impressions:** The daily impression figure in row 3 is converted into a 30-day estimate of 33 million. The original value and period are retained.
5. **Geography:** `IN` is normalised to `India`. Ambiguous values such as `Metro`, `South India`, and `AP;Telangana` are retained and flagged for further standardisation.
6. **Product identity:** Sun TV and Sun NXT remain separate inventory products.
7. **Pricing:** The floor and average CPM values for row 5 are preserved pending source confirmation.
8. **Availability and classification:** Records with zero impressions or unresolved platform/format mismatches are blocked from planner-facing use until verified.

### Record status definitions

- **Clean:** No detected issue requiring further review.
- **Needs Review:** One or more data issues require confirmation or correction.
- **Blocked - verification required:** The record has a critical availability or classification issue and should not be presented as confirmed, planner-ready inventory.

## 5. Audit Limitations

- The dataset contains only 16 sample records. Findings should not be treated as estimates of the quality of the full inventory catalogue.
- Duplicate matching is a candidate-generation process, not proof that two records represent the same inventory.
- Matching scores are heuristic prioritisation scores, not calibrated probabilities.
- Public information may confirm a publisher or app identity but does not automatically prove that a particular source has authorised access to that inventory.
- The freshness audit uses 10 December 2026 as its reference date. This should be configurable in a production pipeline.

## 6. Outcome

The audit and cleaning process produced a reviewable dataset without discarding potentially useful source information. The next step is to map these source records into a canonical inventory model, verify publisher and supply relationships, and introduce measurable quality gates before inventory is exposed to buyers.
