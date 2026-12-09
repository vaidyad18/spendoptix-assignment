# Inventory Data Cleaning Assumptions

## General approach
- The original raw_inventory.csv is preserved and never overwritten.
- No inventory records are deleted.
- No suspected duplicate records are merged automatically.
- Unverified values are flagged instead of guessed.

## Currency
- INR records retain their original CPM values in the normalized INR fields.
- USD records retain their original currency and CPM values.
- USD-to-INR conversion is not performed because no verified exchange
  rate and conversion date have been established.
- FX fields remain blank until a documented rate is available.

## Geography
- The alias IN is normalized to India.
- Ambiguous values such as Metro, South India, and AP;Telangana
  are preserved and require clarification.
- Missing geography remains missing.

## Impressions
- Monthly impressions remain unchanged.
- Daily impressions are multiplied by 30 to produce an estimated
  monthly value.
- This is an estimate, not a verified monthly delivery commitment.

## Inventory identity
- JioCinema/JioHotstar, News18 Tamil Nadu/News18 TamilNadu,
  and ZEE5/Zee5 are treated as potential duplicate pairs.
- They are not merged without publisher or inventory-level verification.
- Sun TV and Sun NXT are treated as separate products despite
  sharing a parent company.

## Availability and platform
- Zero-impression inventory is blocked pending availability verification.
- Suspected platform mismatches are blocked pending source verification.
- Blocking is an operational precaution, not a claim that the inventory
  can never be sold.

## Status definitions
- Clean: No issue was detected by the current audit rules.
- Needs Review: One or more issues require investigation.
- Blocked: Inventory should not be treated as verified sellable
  inventory until a critical availability or platform issue is resolved.