#!/usr/bin/env python3
"""Fetch publisher ads.txt/app-ads.txt and optionally validate seller IDs.

By default this performs a fast, reproducible collection pass only. Pass
--validate-sellers-json to check seller IDs against sellers.json. Validation
downloads each ad-system sellers.json at most once, then reuses its index.

This crawler records evidence; it does not certify inventory or infer that a
seller declaration applies to a particular app, device, package, or deal.
Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
PUBLISHERS_FILE = ROOT / "config" / "publisher_domains.json"
OUTPUT_DIR = ROOT / "data" / "publisher_verification"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

# Google publishes sellers.json at this storage URL rather than
# https://google.com/sellers.json. Other domains use the standard /sellers.json path.
SELLERS_JSON_URLS = {
    "google.com": "https://storage.googleapis.com/adx-rtb-dictionaries/sellers.json",
}


def fetch(url: str, timeout: int) -> tuple[int | None, str, str]:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
            return response.status, response.geturl(), body
    except HTTPError as exc:
        return exc.code, url, ""
    except (URLError, TimeoutError, OSError) as exc:
        return None, url, f"FETCH_ERROR: {exc}"


def parse_seller_lines(body: str, publisher: str, file_type: str, file_url: str):
    rows = []
    for line_number, raw in enumerate(body.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line or ("=" in line and "," not in line):
            continue
        fields = [part.strip() for part in line.split(",")]
        if len(fields) < 3:
            continue
        system, seller_id, relationship = fields[:3]
        if not re.fullmatch(r"[A-Za-z0-9.-]+", system):
            continue
        if not seller_id or relationship.upper() not in {"DIRECT", "RESELLER"}:
            continue
        rows.append({
            "publisher": publisher,
            "file_type": file_type,
            "file_url": file_url,
            "line_number": line_number,
            "ad_system_domain": system.lower(),
            "seller_id": seller_id,
            "relationship": relationship.upper(),
            "certification_authority_id": fields[3] if len(fields) > 3 else "",
            "sellers_json_status": "Not checked",
            "seller_name": "",
            "seller_domain": "",
            "seller_type": "",
        })
    return rows


def load_sellers_index(domain: str, timeout: int, cache: dict):
    """Fetch and index sellers.json once per ad-system domain."""
    if domain in cache:
        return cache[domain]

    url = SELLERS_JSON_URLS.get(domain, "https://" + domain + "/sellers.json")
    status, final_url, body = fetch(url, timeout)
    if status != 200:
        result = (f"Fetch failed: HTTP {status}" if status else body, {})
        cache[domain] = result
        return result

    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        result = ("Invalid JSON", {})
        cache[domain] = result
        return result

    sellers = data.get("sellers", []) if isinstance(data, dict) else []
    index = {
        str(seller.get("seller_id", "")): seller
        for seller in sellers
        if isinstance(seller, dict) and seller.get("seller_id") is not None
    }
    result = (f"Loaded sellers.json ({final_url})", index)
    cache[domain] = result
    return result


def validate_seller(row: dict, timeout: int, cache: dict):
    domain = row["ad_system_domain"]
    load_status, sellers_index = load_sellers_index(domain, timeout, cache)
    if not sellers_index:
        if load_status.startswith("Loaded sellers.json"):
            row["sellers_json_status"] = "Seller ID not found in fetched file (sellers.json contained 0 seller records)"
        else:
            row["sellers_json_status"] = load_status
        return

    match = sellers_index.get(row["seller_id"])
    if not match:
        row["sellers_json_status"] = "Seller ID not found in fetched file"
        return

    row["sellers_json_status"] = load_status.replace("Loaded ", "Found in ")
    row["seller_name"] = match.get("name", "")
    row["seller_domain"] = match.get("domain", "")
    row["seller_type"] = match.get("seller_type", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=int, default=5,
                        help="Per-request timeout in seconds (default: 5)")
    parser.add_argument("--validate-sellers-json", action="store_true",
                        help="Validate seller IDs; each ad-system sellers.json is fetched once")
    args = parser.parse_args()

    if args.timeout < 1:
        parser.error("--timeout must be at least 1 second")

    if not PUBLISHERS_FILE.exists():
        raise SystemExit(f"Missing config: {PUBLISHERS_FILE}")

    publishers = json.loads(PUBLISHERS_FILE.read_text(encoding="utf-8"))
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    checked_at = datetime.now(timezone.utc).isoformat()
    evidence_rows = []
    fetch_rows = []
    sellers_json_cache = {}

    for publisher in publishers:
        name = publisher["publisher"]
        domain = publisher["domain"].strip().lower()
        for file_type in ("ads.txt", "app-ads.txt"):
            url = f"https://{domain}/{file_type}"
            status, final_url, body = fetch(url, args.timeout)
            fetch_rows.append({
                "publisher": name,
                "requested_url": url,
                "final_url": final_url,
                "http_status": status if status is not None else "",
                "checked_at_utc": checked_at,
                "result": "Fetched" if status == 200 else (body if status is None else "Not available"),
            })
            if status == 200:
                parsed = parse_seller_lines(body, name, file_type, final_url)
                for row in parsed:
                    row["checked_at_utc"] = checked_at
                    if args.validate_sellers_json:
                        validate_seller(row, args.timeout, sellers_json_cache)
                    evidence_rows.append(row)
                safe_name = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
                (OUTPUT_DIR / f"{safe_name}_{file_type.replace('.', '_')}.txt").write_text(
                    body, encoding="utf-8"
                )
            time.sleep(0.25)

    fetch_path = OUTPUT_DIR / "file_fetch_results.csv"
    with fetch_path.open("w", newline="", encoding="utf-8-sig") as handle:
        fields = ["publisher", "requested_url", "final_url", "http_status", "checked_at_utc", "result"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(fetch_rows)

    sellers_path = OUTPUT_DIR / "seller_declarations.csv"
    fields = [
        "publisher", "file_type", "file_url", "line_number", "ad_system_domain",
        "seller_id", "relationship", "certification_authority_id",
        "sellers_json_status", "seller_name", "seller_domain", "seller_type",
        "checked_at_utc",
    ]
    with sellers_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(evidence_rows)

    print(f"Publisher files checked: {len(fetch_rows)}")
    print(f"Seller declarations parsed: {len(evidence_rows)}")
    if args.validate_sellers_json:
        print(f"Distinct sellers.json domains checked: {len(sellers_json_cache)}")
    else:
        print("sellers.json validation: skipped (pass --validate-sellers-json to enable)")
    print(f"Fetch report: {fetch_path}")
    print(f"Seller report: {sellers_path}")
    print("Review each row manually. A domain-level declaration does not prove package-level or CTV authorisation.")


if __name__ == "__main__":
    main()
