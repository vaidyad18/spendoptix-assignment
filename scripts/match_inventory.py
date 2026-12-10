from pathlib import Path
import json
import re
import pandas as pd
from itertools import combinations

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "raw_inventory.csv"
OUTPUT_FILE = BASE_DIR / "data" / "inventory_match_candidates.csv"
RULES_FILE = BASE_DIR / "config" / "validation_rules.json"


def normalize_name(value):
    """Normalize names for comparison without changing original values."""
    if pd.isna(value):
        return ""

    value = str(value).lower().strip()
    return re.sub(r"[^a-z0-9]", "", value)


def get_alias_group(name, alias_groups):
    """Look up an explicitly configured alias group."""
    normalized = normalize_name(name)
    return alias_groups.get(normalized)


def compare_attributes(a, b):
    """Identify attributes that differ between two candidate records."""
    fields = ["platform_type", "language", "geo"]
    conflicts = []

    for field in fields:
        value_a = a.get(field)
        value_b = b.get(field)

        if pd.isna(value_a) and pd.isna(value_b):
            continue

        normalized_a = normalize_name(value_a)
        normalized_b = normalize_name(value_b)

        if normalized_a != normalized_b:
            conflicts.append(
                f"{field}: '{value_a}' vs '{value_b}'"
            )

    if normalize_name(a.get("publisher")) != normalize_name(
        b.get("publisher")
    ):
        conflicts.append(
            f"publisher: '{a.get('publisher')}' vs '{b.get('publisher')}'"
        )

    return conflicts


def find_match_reason(a, b, alias_groups):
    app_a = normalize_name(a["app_or_channel"])
    app_b = normalize_name(b["app_or_channel"])

    publisher_a = normalize_name(a["publisher"])
    publisher_b = normalize_name(b["publisher"])

    # Strong candidate: same normalized app and same publisher.
    if app_a == app_b and publisher_a == publisher_b:
        return "Exact normalized app name and publisher", 0.95

    # Candidate based on an explicitly maintained alias relationship.
    alias_a = get_alias_group(a["app_or_channel"], alias_groups)
    alias_b = get_alias_group(b["app_or_channel"], alias_groups)

    if alias_a and alias_a == alias_b:
        return "Known alias relationship requiring verification", 0.80

    return None, None


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Raw inventory not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)
    rules = json.loads(RULES_FILE.read_text(encoding="utf-8"))
    alias_groups = {
        normalize_name(name): group
        for name, group in rules.get("known_alias_groups", {}).items()
    }

    required_columns = [
        "row_id",
        "publisher",
        "app_or_channel",
        "platform_type",
        "language",
        "geo",
        "source",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    candidates = []

    # Compare every pair of inventory records.
    for index_a, index_b in combinations(df.index, 2):
        a = df.loc[index_a]
        b = df.loc[index_b]

        reason, score = find_match_reason(a, b, alias_groups)

        if reason is None:
            continue

        conflicts = compare_attributes(a, b)

        candidates.append({
            "row_id_1": a["row_id"],
            "row_id_2": b["row_id"],
            "publisher_1": a["publisher"],
            "publisher_2": b["publisher"],
            "app_1": a["app_or_channel"],
            "app_2": b["app_or_channel"],
            "source_1": a["source"],
            "source_2": b["source"],
            "match_reason": reason,
            "heuristic_match_score": score,
            "attribute_conflicts": " | ".join(conflicts),
            "review_status": "Pending human review",
            "recommended_action": (
                "Verify identifiers and ownership before linking"
            ),
        })

    result = pd.DataFrame(candidates)

    if result.empty:
        result = pd.DataFrame(columns=[
            "row_id_1",
            "row_id_2",
            "publisher_1",
            "publisher_2",
            "app_1",
            "app_2",
            "source_1",
            "source_2",
            "match_reason",
            "heuristic_match_score",
            "attribute_conflicts",
            "review_status",
            "recommended_action",
        ])

    result.to_csv(OUTPUT_FILE, index=False)

    print("========== INVENTORY MATCHING POC ==========")
    print(f"Inventory records scanned: {len(df)}")
    print(f"Candidate pairs found: {len(result)}")

    if not result.empty:
        print("\nCandidate matches:")
        print(
            result[
                [
                    "row_id_1",
                    "row_id_2",
                    "app_1",
                    "app_2",
                    "match_reason",
                    "heuristic_match_score",
                ]
            ].to_string(index=False)
        )

    print("\nNo records were automatically merged.")
    print(f"Candidate report saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
