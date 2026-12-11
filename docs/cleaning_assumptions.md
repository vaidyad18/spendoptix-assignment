# Inventory Data Cleaning Assumptions

## Preservation and identity
- Raw source columns are never overwritten; normalization is additive.
- No source row is deleted or merged.
- provisional_inventory_id is a row-level working key, not a verified canonical ID.
- candidate_match_group groups records for human review only; it does not assert identity.
- Canonical IDs must be assigned after stable identifiers and ownership are verified.

## Currency and pricing
- INR values are copied into normalized INR fields.
- USD values remain in USD; no FX rate is invented.
- The row 5 floor/average contradiction is not silently corrected. Hold until definitions and source values are confirmed.
- Floor CPM and average CPM are distinct fields. A query cap must state which one it filters.

## Impressions
- Daily impressions are multiplied by 30 for a monthly-equivalent estimate.
- This is an estimate, not a verified monthly delivery commitment.
- Original value and period remain unchanged.

## Geography
- IN is normalized to India.
- Explicit Tamil Nadu, Kerala and Chennai values are placed in state/city fields.
- AP;Telangana is expanded to Andhra Pradesh; Telangana but is not assigned to a city.
- Metro and South India remain broad regions requiring definitions.
- Missing geography remains missing.

## Evidence-backed suggestions
- Polimer News is suggested as Tamil based on its official About page and TRAI channel list. Package-level targeting still requires source confirmation.
- Swiggy is suggested as an in-app/mobile app because its Google Play listing identifies a mobile application. This does not rule out a separate CTV product; publisher confirmation is required.
- Both Tinder and Bumble appear in the Youth Pack. Require age eligibility and brand-safety review for both.

## Freshness
- Active offers should be refreshed within 30 days; this threshold supports the proposed 95% freshness gate.
- The audit reference date is 11 December 2026. Records older than 30 days are flagged for refresh.

## Planner visibility and sellability
- `visible` means no detected data-quality issue; `warning` means discoverable with review flags; `hidden` means blocked by a critical issue.
- Planner visibility does not mean the offer is cleared for activation.

## Sellability
- No row is marked sellable for activation. The sample does not establish inventory-level seller authorization, current availability, or a valid deal path.
- A hold is an operational gate, not a claim that the publisher can never sell the inventory.
