# Inventory Matching Method

## Objective

The purpose of this proof of concept is to identify potentially duplicate inventory records across multiple sources.

The same publisher or app may appear under different names in different curator feeds. If these records are treated as separate inventory, planners may see duplicate options and estimated impressions may be double-counted.

## Matching Approach

The script compares inventory records pairwise using:

1. **Name normalisation:** Converts names to lowercase and removes spaces and special characters.
2. **Publisher comparison:** Checks whether the publisher names match.
3. **Explicit alias mapping:** Uses a small, manually maintained alias registry for known naming changes.
4. **Attribute comparison:** Highlights differences in platform, language, geography and publisher.
5. **Human review:** Exports candidate matches for verification rather than automatically merging records.

## Expected Candidate Matches

| Records | Candidate relationship | Reason |
|---|---|---|
| Rows 1 and 2 | JioCinema / JioHotstar | JioStar's official 14 February 2025 announcement says JioCinema and Disney+ Hotstar were brought together in JioHotstar; this confirms a product transition, not identical source-offer scope. |
| Rows 6 and 7 | News18 Tamil Nadu / News18 TamilNadu | Normalised names and matching publisher. |
| Rows 12 and 13 | ZEE5 / Zee5 | Normalised names and matching publisher. |

Sun TV and Sun NXT should remain separate inventory items because they represent different products, even though they share a parent publisher.

## Output

The script generates:

`data/inventory_match_candidates.csv`

Each candidate includes:

- Source record IDs
- Publisher and app names
- Matching reason
- Heuristic match score
- Attribute conflicts
- Review status
- Recommended next action

## Limitations

- The alias registry is manually maintained and currently sample-specific.
- The matching score is a heuristic prioritisation score, not a statistically calibrated probability.
- Similar names do not prove identical inventory.
- Ownership changes and app rebranding require external verification.
- The POC does not automatically merge or delete records.

## Evidence and Source-of-Truth Hierarchy

JioStar's [official announcement](https://www.jiostar.com/news/jiohotstar-unveiling-infinite-possibilities/) says JioHotstar brought together JioCinema and Disney+ Hotstar. The merger is therefore a public fact, not merely a name guess. However, row 1 and row 2 remain candidate source offers: compare app/store identifiers, content rights, inventory scope, seller path and deal IDs before linking their offers to one canonical item.

For conflict resolution, use this evidence hierarchy: direct publisher confirmation and deal-level evidence; official ads.txt/app-ads.txt declarations cross-checked with sellers.json; source/curator feeds; normalized names and inferred aliases. Preserve source values and record provenance, reviewer and timestamp for every override.

## Production Improvements

A production implementation should use stable identifiers such as app bundle IDs, store listing IDs, official domains and verified publisher IDs.

It should also maintain an auditable review workflow containing evidence, reviewer decisions, timestamps and match history.

The goal is to reduce duplicate inventory while avoiding false merges that could combine genuinely different products.
