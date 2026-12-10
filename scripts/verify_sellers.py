#!/usr/bin/env python3
"""Fetch publisher ads.txt/app-ads.txt and optionally validate seller IDs.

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
USER_AGENT = "SpendOptix-Assignment-Verification/1.0"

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
        if not line or "=" in line and "," not in line:
            continue
        fields = [part.strip() for part in line.split(",")]
        if len(fields) < 3:
            continue
        system, seller_id, relationship = fields[:3]
        if not re.fullmatch(r"[A-Za-z0-9.-]+", system):
            continue
        if relationship.upper() not in {"DIRECT", "RESELLER"}:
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


def validate_seller(row: dict, timeout: int):
    # Google hosts sellers.json on its published storage endpoint.
    # Other ad-system domains use the standard /sellers.json location.
    domain = row["ad_system_domain"]
    url = SELLERS_JSON_URLS.get(domain, "https://" + domain + "/sellers.json")
    status, final_url, body = fetch(url, timeout)
    if status != 200:
        row["sellers_json_status"] = f"Fetch failed: HTTP {status}" if status else body
        return
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        row["sellers_json_status"] = "Invalid JSON"
        return
    sellers = data.get("sellers", []) if isinstance(data, dict) else []
    match = next((s for s in sellers if str(s.get("seller_id", "")) == row["seller_id"]), None)
    if not match:
        row["sellers_json_status"] = "Seller ID not found in fetched file"
        return
    row["sellers_json_status"] = f"Found in sellers.json ({final_url})"
    row["seller_name"] = match.get("name", "")
    row["seller_domain"] = match.get("domain", "")
    row["seller_type"] = match.get("seller_type", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=int, default=20)
    parser.add_argument("--skip-sellers-json", action="store_true")
    args = parser.parse_args()

    if not PUBLISHERS_FILE.exists():
        raise SystemExit(f"Missing config: {PUBLISHERS_FILE}")

    publishers = json.loads(PUBLISHERS_FILE.read_text(encoding="utf-8"))
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    checked_at = datetime.now(timezone.utc).isoformat()
    evidence_rows = []
    fetch_rows = []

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
                    if not args.skip_sellers_json:
                        validate_seller(row, args.timeout)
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
    print(f"Fetch report: {fetch_path}")
    print(f"Seller report: {sellers_path}")
    print("Review each row manually. A domain-level declaration does not prove package-level or CTV authorisation.")


if __name__ == "__main__":
    main()
