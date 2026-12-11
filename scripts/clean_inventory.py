from pathlib import Path
import pandas as pd
import json

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = BASE_DIR / "data" / "raw_inventory.csv"
ISSUES_FILE = BASE_DIR / "data" / "data_quality_issues.csv"
MATCHES_FILE = BASE_DIR / "data" / "inventory_match_candidates.csv"
OUTPUT_FILE = BASE_DIR / "data" / "cleaned_inventory.csv"
ASSUMPTIONS_FILE = BASE_DIR / "docs" / "cleaning_assumptions.md"

df = pd.read_csv(RAW_FILE)
issues_df = pd.read_csv(ISSUES_FILE)
matches_df = pd.read_csv(MATCHES_FILE)
rules = json.loads((BASE_DIR / "config" / "validation_rules.json").read_text(encoding="utf-8"))

# Preserve every supplied field. Add normalized and proposed fields separately.
df["normalized_geo"] = df["geo"].fillna("").astype(str).str.strip()
df["normalized_geo"] = df["normalized_geo"].replace({"IN": "India", "": pd.NA})

# Parse only explicit geography values; broad labels remain unexpanded.
df["normalized_country"] = pd.NA
df["normalized_state"] = pd.NA
df["normalized_city"] = pd.NA
df["normalized_region"] = pd.NA
df.loc[df["geo"].isin(["India", "IN"]), "normalized_country"] = "India"
df.loc[df["geo"].isin(["Tamil Nadu", "Kerala"]), "normalized_state"] = df["geo"]
df.loc[df["geo"].eq("Chennai"), "normalized_city"] = "Chennai"
df.loc[df["geo"].eq("South India"), "normalized_region"] = "South India"
df.loc[df["geo"].eq("Metro"), "normalized_region"] = "Metro (definition required)"
df.loc[df["geo"].eq("AP;Telangana"), "normalized_state"] = "Andhra Pradesh; Telangana"

# No unsupported FX rate is invented.
df["normalized_floor_cpm_inr"] = pd.to_numeric(df["floor_cpm"], errors="coerce").where(df["currency"].eq("INR"))
df["normalized_avg_cpm_inr"] = pd.to_numeric(df["avg_cpm"], errors="coerce").where(df["currency"].eq("INR"))
df["fx_rate_to_inr"] = pd.NA
df["fx_rate_date"] = pd.NA

# Daily impressions become an explicitly labelled 30-day estimate.
df["normalized_est_impressions"] = pd.to_numeric(df["est_impressions"], errors="coerce")
df["normalized_impr_period"] = df["impr_period"].astype(str).str.lower()
daily = df["normalized_impr_period"].eq("daily")
df.loc[daily, "normalized_est_impressions"] *= 30
df.loc[daily, "normalized_impr_period"] = "monthly"
df["impressions_normalization_method"] = "Original monthly source value"
df.loc[daily, "impressions_normalization_method"] = "Daily source value multiplied by 30; estimate only"

# Candidate groups are review queues, not canonical identity decisions.
candidate_groups = {}
for match_number, pair in enumerate(matches_df.itertuples(index=False), start=1):
    group_id = f"MATCH-{match_number:03d}"
    candidate_groups[int(pair.row_id_1)] = group_id
    candidate_groups[int(pair.row_id_2)] = group_id

df["candidate_match_group"] = df["row_id"].map(candidate_groups).fillna("")
df["provisional_inventory_id"] = df["row_id"].map(lambda x: f"INV-SAMPLE-ROW-{int(x):03d}")
df["canonical_identity_status"] = df["candidate_match_group"].map(
    lambda x: "Pending human review" if x else "Provisional; not externally verified"
)

# Evidence-backed suggestions are separate from source values.
df["suggested_platform_type"] = ""
df["suggested_language"] = ""
df["suggestion_confidence"] = ""
df["suggestion_evidence"] = ""

for app_name, suggestion in rules.get("suggested_attributes", {}).items():
    mask = df["app_or_channel"].astype(str).str.casefold().eq(app_name)
    for field in ("suggested_platform_type", "suggested_language"):
        if field in suggestion:
            df.loc[mask, field] = suggestion[field]
    df.loc[mask, "suggestion_confidence"] = suggestion.get("confidence", "")
    df.loc[mask, "suggestion_evidence"] = suggestion.get("evidence", "")

for app_name, language in rules.get("expected_languages", {}).items():
    mask = df["app_or_channel"].astype(str).str.casefold().eq(app_name)
    df.loc[mask, "suggested_language"] = language
    df.loc[mask, "suggestion_confidence"] = "High"
    evidence = rules.get("language_evidence", {}).get(app_name, "")
    df.loc[mask, "suggestion_evidence"] = (
        f"Public evidence indicates {language}: {evidence}. Package-level language still needs confirmation."
    )

for youth_rule in rules.get("youth_package_rules", []):
    app_names = {name.casefold() for name in youth_rule["apps"]}
    mask = (
        df["app_or_channel"].astype(str).str.casefold().isin(app_names)
        & df["package_name"].eq(youth_rule["package_name"])
    )
    df.loc[mask, "suggestion_confidence"] = "High"
    df.loc[mask, "suggestion_evidence"] = (
        "Youth package placement: require audience eligibility, 18+ controls and brand-safety review"
    )

# Attach audit findings to source rows.
if not issues_df.empty:
    grouped = issues_df.groupby("row_id").agg(
        issues=("problem", lambda s: " | ".join(map(str, s))),
        issue_count=("problem", "size"),
        issue_categories=("category", lambda s: list(map(str, s))),
    )
    df = df.join(grouped, on="row_id")
else:
    df["issues"] = ""
    df["issue_count"] = 0
    df["issue_categories"] = [[] for _ in range(len(df))]

df["issues"] = df["issues"].fillna("")
df["issue_count"] = df["issue_count"].fillna(0).astype(int)
df["issue_categories"] = df["issue_categories"].apply(lambda x: x if isinstance(x, list) else [])

critical_categories = {"Availability", "Platform mismatch", "Pricing", "Currency"}
def row_gate(row):
    categories = set(row["issue_categories"])
    if categories & critical_categories:
        return "Blocked - verification required"
    if row["issue_count"] > 0 or row["candidate_match_group"]:
        return "Needs Review"
    return "Clean"

df["data_quality_status"] = df.apply(row_gate, axis=1)

# No row is cleared for activation without inventory-level seller and deal evidence.
df["sellable_for_activation"] = False
df["sellability_reason"] = "Not cleared: sample lacks complete inventory-level seller authorization, availability and deal evidence"

# Planner visibility is separate from activation sellability.
df["planner_visibility"] = df["data_quality_status"].map({
    "Clean": "visible",
    "Needs Review": "warning",
    "Blocked - verification required": "hidden",
}).fillna("hidden")
df.loc[df["data_quality_status"].str.startswith("Blocked"), "sellability_reason"] = "Hold: critical data issue plus missing inventory-level authorization evidence"

df = df.drop(columns=["issue_categories"])
df.to_csv(OUTPUT_FILE, index=False)

assumptions = """# Inventory Data Cleaning Assumptions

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

## Sellability
- Planner visibility is separate from activation sellability: Clean rows are visible, Needs Review rows carry warnings, and critical blocked rows are hidden.
- No row is marked sellable for activation. The sample does not establish inventory-level seller authorization, current availability, or a valid deal path.
- A hold is an operational gate, not a claim that the publisher can never sell the inventory.
"""
ASSUMPTIONS_FILE.write_text(assumptions, encoding="utf-8")

print(f"Cleaned {len(df)} records; no rows merged or deleted.")
print(df["data_quality_status"].value_counts().to_string())
print(f"Saved: {OUTPUT_FILE}")
print(f"Saved: {ASSUMPTIONS_FILE}")
