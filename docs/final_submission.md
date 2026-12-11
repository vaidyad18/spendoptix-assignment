# SpendOptix: Inventory Data Quality & Product Proposal

## 1. Executive Summary

I audited 16 sample inventory records and built Python workflows for data-quality checks, conservative cleaning, candidate matching and publisher seller-file verification. My recommendation is to establish source-backed canonical inventory identity and verify supply before exposing offers to media planners.

## 2. Data Diagnosis and Cleaning

The audit findings are record-level flags; multiple findings may relate to the same record or candidate pair. They are not counts of independent business problems.

**Five highest-priority risks**

1. **Potential duplicate inventory:** Three candidate pairs represent 149.9M of 289.6M monthly-equivalent record impressions (51.8%). This is an upper-bound exposure measure, not proven duplicated reach; identity and overlap need verification.
2. **Impression-period inconsistency:** Row 3's 1.1M daily impressions become an estimated 33M over 30 days. Treating daily as monthly understates its monthly-equivalent volume by 31.9M.
3. **Platform and format mismatches:** Swiggy is labelled CTV and GQ India is labelled CTV with a 300x250 display format.
4. **Currency and pricing validity:** Row 2 is in USD while other rows use INR; row 5's ₹120 floor exceeds its ₹95 average.
5. **Availability and brand suitability:** Row 15 has zero estimated impressions. Tinder and Bumble both appear in a Youth Pack and require age and brand-safety controls.

**Cleaning decisions:** All 16 rows are retained. Original fields remain unchanged. Normalized fields, suggested corrections, evidence notes and provisional row-level IDs are separate. Provisional IDs are not canonical publisher/app IDs. Potential duplicates are grouped for review, not merged. USD is not converted without a documented FX rate and date. Daily impressions are multiplied by 30 as an estimate, not a delivery commitment. No row is marked cleared for activation because inventory-level seller authorisation, current availability and deal evidence are not established.

## 3. Canonical Inventory Model

The model separates publishers, inventory items, aliases, packages, sources, source offers and buyer-specific deals. Junction tables support many-to-many package and source relationships. Source-specific pricing and impressions remain attached to offers, avoiding accidental aggregation of potentially overlapping supply.

The matching POC identifies candidate pairs for JioCinema/JioHotstar, News18 Tamil Nadu/News18 TamilNadu, and ZEE5/Zee5. JioStar publicly announced that JioCinema and Disney+ Hotstar were brought together in JioHotstar in February 2025 ([official announcement](https://www.jiostar.com/news/jiohotstar-unveiling-infinite-possibilities/)). This confirms a product transition, but not that the two source offers have identical inventory scope or supply paths. The script uses normalized names plus a small explicit alias registry. Scores are heuristic review-prioritisation signals, not match probabilities. No records are automatically merged.

Matching should prioritize bundle/store IDs, official domains, seller identifiers and publisher confirmation. Similar names and shared parent companies are supporting signals only. The proposed source-of-truth hierarchy is: **direct publisher confirmation and deal evidence > official ads.txt/app-ads.txt plus matching sellers.json > curator feed > name-based inference**. Conflicts remain visible with provenance and human review.

**Proposed quality gates:** 100% mandatory sourced package-field completeness; alias duplicate rate below 2%; 95% of active offers refreshed within 30 days; at least 98% of source offers linked to a reviewed canonical identity; 100% valid pricing for active offers. These are targets, not measured sample results.

## 4. Public Publisher Verification

I reviewed ZEE5, Network18, Sun TV Network and Swiggy using app-store listings, publisher information and available seller-file evidence.

- **ZEE5:** Public app/legal information identifies Z5X Global FZ-LLC as operator. Rows 12–13 are candidate aliases with conflicting language coverage. The configured ZEE5 ads.txt/app-ads.txt endpoints returned HTTP 403 in the latest automated run; the www-host browser retrieval did not expose current file contents. Seller authorisation for the sample offer remains unverified.
- **Network18:** Its annual report identifies News18 Tamil Nadu as a regional TV channel. The retrieved `news18.com` files contain 1,612 declarations (456 DIRECT, 1,156 RESELLER). Top declared ad systems:

  | Ad system | DIRECT | RESELLER |
  |---|---:|---:|
  | Google | 68 | 73 |
  | PubMatic | 27 | 109 |
  | Rubicon Project / Magnite | 20 | 96 |

  These are `news18.com` domain-level declarations, not proof of a seller path for the News18 Tamil Nadu CTV channel or a specific deal.
- **Sun TV Network:** Sun TV and Sun NXT are different products: a television channel and an OTT app. They should remain separate inventory items. Both configured Sun NXT seller-file endpoints returned HTTP 403; a browser retrieval attempt could not expose current file contents, so its seller path remains unverified.
- **Swiggy:** Its Play listing identifies Swiggy Limited as the mobile-app developer. The retrieved Swiggy app-ads.txt returned HTTP 200 and declares `google.com, pub-2814910563621907, DIRECT`. The seller ID matched a sellers.json entry identifying Swiggy Limited (`swiggy.com`); this is domain-level identity evidence only and does not establish authorisation for row 8's exact inventory.

I added `scripts/verify_sellers.py` to fetch ads.txt/app-ads.txt and parse DIRECT/RESELLER declarations. The 11 December collection run retrieved 4 of 8 configured files: Network18 and Swiggy ads.txt/app-ads.txt returned HTTP 200; both ZEE5 and both Sun NXT endpoints returned HTTP 403. I attempted to open the `www`-hosted ZEE5 and Sun NXT files through the available browser retrieval, but could not retrieve current file contents. The crawler is now configured to retry `www` hosts with a browser-like User-Agent; that retry has not yet been executed, so the existing 403 results remain the only confirmed automated status. It parsed 1,614 declarations from the four retrieved files (1,612 Network18 and two Swiggy). The optional sellers.json validation checked 239 distinct domains and reported 1,332 seller-ID matches, 216 IDs not found, 21 HTTP 403 failures and 45 other fetch/lookup errors. These counts describe declaration-level lookups, not unique sellers or an authorisation success rate; ads.txt and app-ads.txt can repeat declarations, and the files include reseller/intermediary entries. The Swiggy Google DIRECT seller ID `pub-2814910563621907` matched a sellers.json entry identifying Swiggy Limited (`swiggy.com`). For the News18 domain, the most frequent declared ad systems were Google (68 DIRECT / 73 RESELLER), PubMatic (27 / 109), and Rubicon Project/Magnite (20 / 96); see the supporting publisher-verification table for further systems. These are `news18.com` domain-level declarations, not proof that any listed path applies to the News18 Tamil Nadu CTV channel or a particular deal. This is stronger domain-level evidence, but it does not prove row 8's exact inventory or CTV authorisation. Network18's declarations likewise do not establish the seller path for rows 6–7 because the sample provides no matching seller ID or deal evidence. A sellers.json match identifies an account; it does not prove that a declaration covers a specific package, app, device, geography, CTV placement or deal. No sample offer is cleared for activation on this evidence alone. The audit now applies a 30-day freshness threshold; 10 of 16 sample records exceed it as of 11 December 2026. Planner visibility is represented separately from activation sellability in the cleaned output.

## 5. Product Thinking

For **"Tamil news on CTV in Chennai, under ₹150 CPM"**, I interpret the cap as floor CPM and display average CPM alongside it. News18 Row 6 is the strongest sample-data match (floor ₹130, average ₹165; CTV needs confirmation). Row 7 is conditional (floor ₹135, average ₹170; Chennai inclusion and duplicate identity need confirmation). Polimer News is a conditional review candidate (floor ₹120, average ₹95): official Polimer and TRAI evidence identifies it as Tamil, contrary to the feed, but the floor/average contradiction and CTV delivery must be resolved. If the cap means average CPM, neither News18 row qualifies and Polimer cannot be trusted until pricing is corrected.

The first feature should be a trustworthy inventory discovery and shortlist flow. Results should expose source, verification date, completeness, CPM basis, seller evidence and conditional/blocked status. Success means a planner can shortlist in under two minutes, five planners use it without a walkthrough, every listed package has complete sourced mandatory fields, and duplicate/misclassification rates decline.

## 6. AI Usage and Manual Verification

AI assistance was used to review code paths, identify edge cases, structure the canonical model and improve documentation. I manually inspected the supplied records, reviewed script outputs and cleaning decisions, checked public publisher/app evidence and distinguished primary-source findings from third-party reports and unresolved seller authorisation.

---

**Supporting detail:** [Data quality and cleaning](data_quality_and_cleaning.md) · [Canonical data model](canonical_data_model.md) · [Publisher verification](publisher_verification.md) · [Product proposal](product_proposal.md) · [Matching method](inventory_matching_method.md) · [Cleaning assumptions](cleaning_assumptions.md). The repository also includes the raw and cleaned CSVs, issue register, match candidates, scripts and publisher verification outputs.
