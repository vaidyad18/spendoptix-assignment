
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

AUDIT_DATE = pd.Timestamp("2026-12-10")
STALE_AFTER_DAYS = 90

INPUT_FILE = BASE_DIR / "data" / "raw_inventory.csv"
OUTPUT_FILE = BASE_DIR / "data" / "data_quality_issues.csv"

df = pd.read_csv(INPUT_FILE)

issues = []

# =====================================================
# 2. ISSUE REPORTING FUNCTION
# =====================================================

def add_issue(row, category, severity, problem, recommendation):

    issues.append({
        "row_id": int(row["row_id"]),
        "category": category,
        "severity": severity,
        "problem": problem,
        "recommendation": recommendation
    })

# =====================================================
# 3. ROW-LEVEL DATA QUALITY CHECKS
# =====================================================

for _, row in df.iterrows():

    # -------------------------------------------------
    # A. Missing values
    # -------------------------------------------------

    if pd.isna(row["geo"]) or str(row["geo"]).strip() == "":
        add_issue(
            row,
            "Completeness",
            "High",
            "Geography is missing",
            "Verify targeting geography with the source"
        )

    if pd.isna(row["avg_cpm"]):
        add_issue(
            row,
            "Completeness",
            "High",
            "Average CPM is missing",
            "Request missing pricing data"
        )

    # -------------------------------------------------
    # B. Currency validation
    # -------------------------------------------------

    if row["currency"] != "INR":
        add_issue(
            row,
            "Currency",
            "Critical",
            f"CPM is denominated in {row['currency']}",
            "Normalize currency using a documented exchange rate and date"
        )

    # -------------------------------------------------
    # C. CPM validation
    # -------------------------------------------------

    if pd.notna(row["avg_cpm"]):

        if row["floor_cpm"] > row["avg_cpm"]:
            add_issue(
                row,
                "Pricing",
                "Critical",
                "Floor CPM exceeds average CPM",
                "Verify floor and average CPM with the source"
            )

    # -------------------------------------------------
    # D. Impression period validation
    # -------------------------------------------------

    if str(row["impr_period"]).lower() == "daily":
        add_issue(
            row,
            "Impressions",
            "High",
            "Impressions are reported daily instead of monthly",
            "Normalize to monthly using a documented assumption"
        )

    # -------------------------------------------------
    # E. Zero impressions
    # -------------------------------------------------

    if row["est_impressions"] <= 0:
        add_issue(
            row,
            "Availability",
            "Critical",
            "Estimated impressions are zero",
            "Verify inventory availability before listing as sellable"
        )

    # -------------------------------------------------
    # F. Platform and format validation
    # -------------------------------------------------

    if (
        row["platform_type"] == "CTV"
        and "Display" in str(row["format"])
    ):
        add_issue(
            row,
            "Platform mismatch",
            "Critical",
            "Display format is classified as CTV",
            "Verify actual delivery environment and format"
        )

    if (
        row["app_or_channel"] == "Swiggy"
        and row["platform_type"] == "CTV"
    ):
        add_issue(
            row,
            "Platform mismatch",
            "Critical",
            "Swiggy is classified as CTV",
            "Verify app inventory and correct platform classification"
        )

    # -------------------------------------------------
    # G. Language validation
    # -------------------------------------------------

    if row["app_or_channel"] == "Polimer News":

        if "Telugu" in str(row["language"]).split(";"):
            add_issue(
                row,
                "Language",
                "High",
                "Polimer News is listed as Telugu",
                "Verify language against publisher information"
            )

    # -------------------------------------------------
    # H. Geography normalization
    # -------------------------------------------------

    geo = row["geo"]

    if pd.notna(geo):

        geo_aliases = {
            "IN": "India",
            "AP": "Andhra Pradesh"
        }

        geo_values = str(geo).split(";")

        if any(value in geo_aliases for value in geo_values):
            add_issue(
                row,
                "Geography normalization",
                "Medium",
                f"Geography contains non-canonical aliases: {geo}",
                "Map aliases to canonical geographic names"
            )

        if geo in ["Metro", "South India"]:
            add_issue(
                row,
                "Geography ambiguity",
                "Medium",
                f"Geography lacks precise targeting definition: {geo}",
                "Define geographic hierarchy and targeting boundaries"
            )

    # -------------------------------------------------
    # I. Data freshness
    # -------------------------------------------------

    last_updated = pd.to_datetime(row["last_updated"])

    age_days = (AUDIT_DATE - last_updated).days

    if age_days > STALE_AFTER_DAYS:
        add_issue(
            row,
            "Freshness",
            "High",
            f"Data is {age_days} days old",
            "Request a fresh source update"
        )

    # -------------------------------------------------
    # J. Brand safety
    # -------------------------------------------------

    if (
        str(row["app_or_channel"]).casefold() in {"tinder", "bumble"}
        and row["package_name"] == "Youth Pack"
    ):
        add_issue(
            row,
            "Brand safety",
            "High",
            f"{row['app_or_channel']} appears in a Youth package",
            "Apply age-eligibility, 18+ and brand-safety controls to the package"
        )

# =====================================================
# 4. CROSS-RECORD VALIDATION
# =====================================================

# -----------------------------------------------------
# A. Potential duplicate inventory aliases
# Normalized-name matching is general; Jio's rebrand relationship is an
# explicit, review-only alias because the publisher names differ.
import re
from itertools import combinations

def normalize_name(value):
    if pd.isna(value):
        return ""
    return re.sub(r"[^a-z0-9]", "", str(value).casefold())

known_alias_groups = {
    "jiocinema": "jio_streaming_service",
    "jiohotstar": "jio_streaming_service",
}

for index_a, index_b in combinations(df.index, 2):
    a, b = df.loc[index_a], df.loc[index_b]
    app_a = normalize_name(a["app_or_channel"])
    app_b = normalize_name(b["app_or_channel"])
    publisher_same = normalize_name(a["publisher"]) == normalize_name(b["publisher"])
    alias_match = (
        known_alias_groups.get(app_a)
        and known_alias_groups.get(app_a) == known_alias_groups.get(app_b)
    )
    exact_name_match = app_a and app_a == app_b and publisher_same

    if exact_name_match or alias_match:
        description = f"Potential inventory alias: {a['app_or_channel']} / {b['app_or_channel']}"
        for _, row in (a, b):
            add_issue(
                row,
                "Potential duplicate",
                "High",
                description,
                "Verify stable app/channel identifiers, ownership and source offer before linking"
            )

# # B. Sun TV vs Sun NXT
# -----------------------------------------------------

sun_rows = df[df["row_id"].isin([3, 4])]

if len(sun_rows) == 2:

    for _, row in sun_rows.iterrows():

        add_issue(
            row,
            "Inventory identity",
            "High",
            "Sun TV and Sun NXT share a parent company but represent different products",
            "Keep separate inventory IDs and verify publisher/platform metadata"
        )

# -----------------------------------------------------
# C. ZEE5 language conflict
# -----------------------------------------------------

zee_rows = df[df["row_id"].isin([12, 13])]

if len(zee_rows) == 2:

    languages = [
        set(str(value).split(";"))
        for value in zee_rows["language"]
    ]

    if languages[0] != languages[1]:

        for _, row in zee_rows.iterrows():

            add_issue(
                row,
                "Attribute conflict",
                "High",
                "Potentially identical ZEE5 inventory has conflicting language coverage",
                "Verify language availability with publisher or source"
            )

# =====================================================
# 5. EXPORT AUDIT FINDINGS
# =====================================================

audit_df = pd.DataFrame(issues)

audit_df.to_csv(OUTPUT_FILE, index=False)

# =====================================================
# 6. PRINT AUDIT SUMMARY
# =====================================================

print("\n========== DATA QUALITY AUDIT ==========")

print("Total inventory records:", len(df))
print("Total issues detected:", len(audit_df))

print("\n========== ISSUES BY CATEGORY ==========")

print(
    audit_df["category"]
    .value_counts()
    .to_string()
)

print("\n========== ISSUES BY SEVERITY ==========")

print(
    audit_df["severity"]
    .value_counts()
    .to_string()
)

print("\n========== DETAILED FINDINGS ==========")

print(
    audit_df.to_string(index=False)
)

print("\n========== EXPORT STATUS ==========")

print(f"Saved audit report: {OUTPUT_FILE}")

print("\nAudit completed successfully!")
