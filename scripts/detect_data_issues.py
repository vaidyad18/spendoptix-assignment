from pathlib import Path
from itertools import combinations
import json
import re
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RULES_FILE = BASE_DIR / "config" / "validation_rules.json"
INPUT_FILE = BASE_DIR / "data" / "raw_inventory.csv"
OUTPUT_FILE = BASE_DIR / "data" / "data_quality_issues.csv"

AUDIT_DATE = pd.Timestamp("2026-12-11")  # Fixed assessment date for reproducibility.

df = pd.read_csv(INPUT_FILE)
rules = json.loads(RULES_FILE.read_text(encoding="utf-8"))
STALE_AFTER_DAYS = int(rules.get("freshness_threshold_days", 30))
issues = []


def normalize_name(value):
    if pd.isna(value):
        return ""
    return re.sub(r"[^a-z0-9]", "", str(value).casefold())


def add_issue(row, category, severity, problem, recommendation):
    issues.append({
        "row_id": int(row["row_id"]),
        "category": category,
        "severity": severity,
        "problem": problem,
        "recommendation": recommendation,
    })


# Row-level completeness, currency, pricing, volume, availability and taxonomy checks.
for _, row in df.iterrows():
    if pd.isna(row["geo"]) or str(row["geo"]).strip() == "":
        add_issue(row, "Completeness", "High", "Geography is missing",
                  "Verify targeting geography with the source")

    if pd.isna(row["avg_cpm"]):
        add_issue(row, "Completeness", "High", "Average CPM is missing",
                  "Request missing pricing data")

    if row["currency"] != "INR":
        add_issue(row, "Currency", "Critical", f"CPM is denominated in {row['currency']}",
                  "Normalize currency using a documented exchange rate and date")

    if pd.notna(row["avg_cpm"]) and row["floor_cpm"] > row["avg_cpm"]:
        add_issue(row, "Pricing", "Critical", "Floor CPM exceeds average CPM",
                  "Verify floor and average CPM definitions and values with the source")

    if str(row["impr_period"]).casefold() == "daily":
        add_issue(row, "Impressions", "High", "Impressions are reported daily instead of monthly",
                  "Normalize to monthly using a documented assumption")

    if row["est_impressions"] <= 0:
        add_issue(row, "Availability", "Critical", "Estimated impressions are zero",
                  "Verify inventory availability before listing as sellable")

    if row["platform_type"] == "CTV" and "Display" in str(row["format"]):
        add_issue(row, "Platform mismatch", "Critical", "Display format is classified as CTV",
                  "Verify actual delivery environment and format")

    for mismatch_rule in rules.get("platform_mismatch_rules", []):
        if (normalize_name(row["app_or_channel"]) == normalize_name(mismatch_rule["app_or_channel"])
                and row["platform_type"] == mismatch_rule["platform_type"]):
            add_issue(row, "Platform mismatch", mismatch_rule.get("severity", "High"),
                      mismatch_rule["problem"], mismatch_rule["recommendation"])

    expected_language = rules.get("expected_languages", {}).get(
        str(row["app_or_channel"]).casefold()
    )
    if expected_language and expected_language.casefold() not in {
        part.strip().casefold() for part in str(row["language"]).split(";")
    }:
        add_issue(row, "Language", "High",
                  f"{row['app_or_channel']} is listed without expected language {expected_language}",
                  f"Verify language against publisher evidence; expected language is {expected_language}")

    geo = row["geo"]
    if pd.notna(geo):
        aliases = {"IN": "India", "AP": "Andhra Pradesh"}
        values = [part.strip() for part in str(geo).split(";")]
        if any(value in aliases for value in values):
            add_issue(row, "Geography normalization", "Medium",
                      f"Geography contains non-canonical aliases: {geo}",
                      "Map aliases to canonical geographic names")
        if geo in ["Metro", "South India"]:
            add_issue(row, "Geography ambiguity", "Medium",
                      f"Geography lacks precise targeting definition: {geo}",
                      "Define geographic hierarchy and targeting boundaries")

    age_days = (AUDIT_DATE - pd.to_datetime(row["last_updated"])).days
    if age_days > STALE_AFTER_DAYS:
        freshness_severity = "Medium" if age_days <= 90 else "High"
        add_issue(row, "Freshness", freshness_severity, f"Data is {age_days} days old",
                  "Request a fresh source update; active offers should be refreshed within 30 days")

    for youth_rule in rules.get("youth_package_rules", []):
        apps = {name.casefold() for name in youth_rule["apps"]}
        if (str(row["app_or_channel"]).casefold() in apps
                and row["package_name"] == youth_rule["package_name"]):
            add_issue(row, "Brand safety", "High",
                      f"{row['app_or_channel']} appears in a Youth package",
                      "Apply age-eligibility, 18+ and brand-safety controls to the package")


# Cross-record candidate generation. All candidate matches remain review-only.
known_alias_groups = {
    normalize_name(name): group
    for name, group in rules.get("known_alias_groups", {}).items()
}

for index_a, index_b in combinations(df.index, 2):
    a, b = df.loc[index_a], df.loc[index_b]
    app_a, app_b = normalize_name(a["app_or_channel"]), normalize_name(b["app_or_channel"])
    publisher_same = normalize_name(a["publisher"]) == normalize_name(b["publisher"])
    alias_match = bool(known_alias_groups.get(app_a) and
                       known_alias_groups.get(app_a) == known_alias_groups.get(app_b))
    exact_match = bool(app_a and app_a == app_b and publisher_same)

    if alias_match or exact_match:
        label = f"{a['app_or_channel']} / {b['app_or_channel']}"
        for row in (a, b):
            add_issue(row, "Potential duplicate", "High",
                    f"Potential inventory alias: {label}",
                    "Verify stable app/channel identifiers, ownership and source offer before linking")

        # Attribute conflicts are only generated for exact-name/same-publisher matches.
        if exact_match and normalize_name(a["language"]) != normalize_name(b["language"]):
            for row in (a, b):
                add_issue(row, "Attribute conflict", "High",
                        f"Potentially identical inventory has conflicting language coverage: {label}",
                        "Verify language availability with publisher or source")


# Distinct products under one publisher must not be merged merely because ownership matches.
for product_rule in rules.get("distinct_products", []):
    publisher_key = normalize_name(product_rule["publisher"])
    app_keys = {normalize_name(app) for app in product_rule["apps"]}
    subset = df[
        df["publisher"].map(normalize_name).eq(publisher_key)
        & df["app_or_channel"].map(normalize_name).isin(app_keys)
    ]
    if set(subset["app_or_channel"].map(normalize_name)) == app_keys:
        for _, row in subset.iterrows():
            add_issue(row, "Inventory identity", "High",
                      f"Products {', '.join(product_rule['apps'])} share a publisher but are distinct products",
                      "Keep separate inventory IDs and verify publisher/platform metadata")


audit_df = pd.DataFrame(issues)
audit_df.to_csv(OUTPUT_FILE, index=False)

print("\n========== DATA QUALITY AUDIT ==========")
print("Total inventory records:", len(df))
print("Total findings:", len(audit_df))
print("\n========== ISSUES BY CATEGORY ==========")
print(audit_df["category"].value_counts().to_string())
print("\n========== ISSUES BY SEVERITY ==========")
print(audit_df["severity"].value_counts().to_string())
print(f"\nSaved audit report: {OUTPUT_FILE}")
print("Audit completed.")
