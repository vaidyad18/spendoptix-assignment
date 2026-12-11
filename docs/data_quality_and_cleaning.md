# Data Quality Diagnosis and Cleaning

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
| Language inconsistency | 5, 12–13 | Polimer News is listed as Telugu, but its official site and TRAI's channel list identify it as Tamil. ZEE5 records also contain conflicting language coverage. | Keep the source value, add a separate evidence-backed Tamil suggestion for Polimer, and confirm package-level targeting. Verify ZEE5 language coverage with the publisher. |
| Platform mismatch | 8, 11 | Swiggy is classified as CTV, while GQ India's CTV record uses a 300x250 display format. These classifications may lead to incorrect buyer targeting. | Confirm the actual device, app environment, and ad format. Block records from planner-facing results until verified. |
| Missing geography | 8 | Without geography, planners cannot reliably determine whether the inventory meets campaign targeting requirements. | Obtain the supported targeting geography from the publisher or source. Do not infer it. |
| Inconsistent geography taxonomy | 1–4, 6–7, 10, 14, 16 | Values mix country codes, cities, states, regions, and broad labels such as Metro. This makes filtering and matching unreliable. | Adopt a standard geography hierarchy with country, state, city, and region fields. Preserve the original source value for traceability. |
| Missing commercial data | 13 | Row 13 has no average CPM, limiting price comparison and package evaluation. | Request the missing value or explicitly mark it unavailable. Do not estimate it from another source offer. |
| Zero estimated impressions | 15 | A record with zero estimated impressions may not represent currently available or deliverable inventory. | Confirm availability and reporting period. Keep it out of sellable inventory until validated. |
| Stale records (30-day threshold) | 1, 3–7, 10–11, 14–15 | Ten of 16 records are older than 30 days as of 11 December 2026. Freshness findings are Medium at 31–90 days and High beyond 90 days. Rows 3, 4 and 7 are 57, 57 and 90 days old respectively; other stale rows are also flagged in the audit output. | Request refreshed source data for every active offer older than 30 days; target at least 95% freshness compliance. |
| Product identity ambiguity | 3–4 | Sun TV and Sun NXT belong to the same parent publisher but represent different products: a linear TV channel and an OTT service. | Maintain separate canonical inventory records under the same publisher. |
| Brand-safety consideration | 10, 16 | Tinder and Bumble both appear in a Youth Pack. Their inclusion requires appropriate age eligibility and campaign suitability controls. | Apply age and brand-safety restrictions to both properties before making the package available. |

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

The following prioritisation considers buyer impact and quantifies the scale where the sample permits. Monthly-equivalent totals use the explicit 30-day assumption for row 3. Candidate-pair volume is only an upper-bound exposure measure because actual overlap is unknown.

| Priority | Issue | Business impact |
|---|---|---|
| 1 | Potential duplicate inventory | The three candidate pairs contain 149.9M of 289.6M monthly-equivalent record impressions (51.8%). This is an upper-bound exposure measure, not proven duplicated reach: identity and overlap still require verification. |
| 2 | Impression-period inconsistency | Row 3's 1.1M daily figure becomes an estimated 33M over 30 days. Treating daily as monthly understates the record's monthly-equivalent volume by 31.9M. |
| 3 | Platform and format mismatches | Swiggy is labelled CTV and GQ India is labelled CTV with a 300x250 display format. Both can mislead buyers about the actual device and placement. |
| 4 | Currency and pricing validity | Row 2 is USD while the others are INR; row 5 has floor ₹120 above average ₹95. Both prevent reliable price comparisons until verified. |
| 5 | Sellability / availability and brand suitability | Row 15 has zero impressions. Tinder and Bumble both sit in a Youth Pack and require age and brand-safety controls. These are inventory-eligibility gates, not cosmetic data issues. |

Freshness, missing fields, language conflicts, geography inconsistencies, and brand safety are also important. They should be addressed as part of the data-quality workflow, even though they are not all separately ranked in the top five.

## 4. Cleaning Decisions and Assumptions

The cleaning process follows a conservative approach: standardise what can be standardised safely, preserve original values, add provisional row-level IDs for workflow only, and flag uncertain records for review. No row-level ID is represented as a verified canonical publisher/app ID.

1. **No destructive changes:** All 16 original rows are retained. Raw fields remain available for comparison. Suggested corrections are stored separately with confidence and evidence notes.
2. **Potential duplicates:** Rows 1–2, 6–7, and 12–13 are flagged as candidate matches. They are not merged without identifier-level verification.
3. **Currency:** INR values are copied into normalised INR fields. The USD record remains unconverted because no FX rate and conversion date were supplied.
4. **Impressions:** The daily impression figure in row 3 is converted once into a 30-day estimate of 33 million. The normalized monthly-equivalent total across all 16 records is 289.6M; do not add the 31.9M uplift again. The original value and period are retained.
5. **Geography:** `IN` is normalised to `India`. Ambiguous values such as `Metro`, `South India`, and `AP;Telangana` are retained and flagged for further standardisation.
6. **Product identity:** Sun TV and Sun NXT remain separate inventory products.
7. **Pricing:** The floor and average CPM values for row 5 are preserved pending source confirmation.
8. **Availability and classification:** Planner visibility is separate from activation sellability: `visible` means no detected data-quality issue, `warning` means discoverable with review flags, and `hidden` means blocked by a critical issue. Records with zero impressions or unresolved platform/format mismatches are hidden until verified. None is cleared for activation without inventory-level seller and deal evidence.

### Record status definitions

- **Clean:** No detected issue requiring further review.
- **Needs Review:** One or more data issues require confirmation or correction.
- **Blocked - verification required:** The record has a critical availability, platform, currency, or pricing issue and should not be presented as confirmed, planner-ready inventory.

## 5. Audit Limitations

- The dataset contains only 16 sample records. Findings should not be treated as estimates of the quality of the full inventory catalogue.
- Duplicate matching is a candidate-generation process, not proof that two records represent the same inventory.
- Matching scores are heuristic prioritisation scores, not calibrated probabilities.
- Public information may confirm a publisher or app identity but does not automatically prove that a particular source has authorised access to that inventory.
- The reproducible freshness audit uses 11 December 2026 as its reference date and a 30-day threshold, matching the proposed 95% active-offer freshness gate. Ten of 16 sample records (62.5%) exceed the threshold; the sample therefore does not meet the target.

## 6. Outcome

The audit and cleaning process produced a reviewable dataset without discarding potentially useful source information. The next step is to map these source records into a canonical inventory model, verify publisher and supply relationships, and introduce measurable quality gates before inventory is exposed to buyers.
