from pathlib import Path
import pandas as pd

# Resolve paths relative to the project root
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "data" / "raw_inventory.csv"
ISSUES_FILE = BASE_DIR / "data" / "data_quality_issues.csv"
OUTPUT_FILE = BASE_DIR / "data" / "cleaned_inventory.csv"
ASSUMPTIONS_FILE = BASE_DIR / "docs" / "cleaning_assumptions.md"

# Load original data and audit findings
df = pd.read_csv(RAW_FILE)
issues_df = pd.read_csv(ISSUES_FILE)

# Preserve original data. All cleaning happens in additional columns.
df["normalized_geo"] = df["geo"].fillna("").astype(str).str.strip()

# Safe geography normalization only
geo_mapping = {
    "IN": "India"
}

df["normalized_geo"] = (
    df["normalized_geo"]
    .replace(geo_mapping)
    .replace("", pd.NA)
)

# Keep currency unchanged. Only populate INR-normalized CPM
# where the original currency is already INR.
df["normalized_floor_cpm_inr"] = pd.to_numeric(
    df["floor_cpm"], errors="coerce"
).where(df["currency"] == "INR")

df["normalized_avg_cpm_inr"] = pd.to_numeric(
    df["avg_cpm"], errors="coerce"
).where(df["currency"] == "INR")

df["fx_rate_to_inr"] = pd.NA
df["fx_rate_date"] = pd.NA

# Normalize impressions to monthly estimates.
# Daily records use an explicit 30-day assumption.
df["normalized_est_impressions"] = pd.to_numeric(
    df["est_impressions"], errors="coerce"
)

df["normalized_impr_period"] = df["impr_period"].astype(str).str.lower()

daily_mask = df["normalized_impr_period"] == "daily"

df.loc[daily_mask, "normalized_est_impressions"] *= 30
df.loc[daily_mask, "normalized_impr_period"] = "monthly"

df["impressions_normalization_method"] = "Original monthly value"

df.loc[
    daily_mask, "impressions_normalization_method"
] = "Daily impressions multiplied by 30 days"

# Collect issue details for every inventory row
issue_lookup = (
    issues_df.groupby("row_id")
    .apply(
        lambda group: pd.Series({
            "issues": " | ".join(
                group["category"].astype(str)
                + ": "
                + group["problem"].astype(str)
            ),
            "issue_count": len(group),
            "issue_categories": list(group["category"].astype(str))
        }),
        include_groups=False
    )
)

df = df.join(issue_lookup, on="row_id")

df["issues"] = df["issues"].fillna("")
df["issue_count"] = df["issue_count"].fillna(0).astype(int)
df["issue_categories"] = df["issue_categories"].apply(
    lambda value: value if isinstance(value, list) else []
)

# Assign inventory identity status.
# These are investigation flags, not confirmed duplicate decisions.
potential_duplicate_rows = {1, 2, 6, 7, 12, 13}
distinct_product_rows = {3, 4}

df["inventory_match_status"] = "Not flagged"

df.loc[
    df["row_id"].isin(potential_duplicate_rows),
    "inventory_match_status"
] = "Potential duplicate - verify before merging"

df.loc[
    df["row_id"].isin(distinct_product_rows),
    "inventory_match_status"
] = "Distinct products - keep separate"

# Assign operational data quality status.
def determine_status(row):
    categories = row["issue_categories"]

    if "Availability" in categories or "Platform mismatch" in categories:
        return "Blocked - verification required"

    if row["issue_count"] > 0:
        return "Needs Review"

    return "Clean"

df["data_quality_status"] = df.apply(determine_status, axis=1)

# Remove helper list column from final CSV.
df = df.drop(columns=["issue_categories"])

# Save cleaned data without changing the raw input.
df.to_csv(OUTPUT_FILE, index=False)

# Document cleaning decisions and assumptions.
assumptions = """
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
"""

ASSUMPTIONS_FILE.write_text(assumptions.strip(), encoding="utf-8")

print("========== CLEANING COMPLETED ==========")
print(f"Original records: {len(df)}")
print(f"Clean records: {len(df)}")
print("\nData quality status:")
print(df["data_quality_status"].value_counts())
print(f"\nCleaned dataset saved: {OUTPUT_FILE}")
print(f"Assumptions saved: {ASSUMPTIONS_FILE}")
