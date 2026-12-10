# SpendOptix | Inventory Data Quality & Product Thinking

A reproducible data-quality audit, publisher verification workflow and product proposal for the Junior Product Manager (Builder) take-home assignment.

## Project structure

```text
spendoptix-assignment/
├── config/
│   ├── publisher_domains.json
│   └── validation_rules.json
├── data/
│   ├── raw_inventory.csv
│   ├── cleaned_inventory.csv
│   ├── data_quality_issues.csv
│   ├── inventory_match_candidates.csv
│   └── publisher_verification/       # created by seller crawler
├── docs/
│   ├── final_submission.md
│   ├── part1_data_diagnosis.md
│   ├── canonical_model.md
│   ├── part3_public_verification.md
│   ├── part4_product_thinking.md
│   ├── matching_poc.md
│   └── cleaning_assumptions.md
├── scripts/
│   ├── audit_inventory.py
│   ├── detect_data_issues.py
│   ├── clean_inventory.py
│   ├── match_inventory.py
│   └── verify_sellers.py
├── requirements.txt
└── README.md
```

## Setup

Use Python 3.12 or later. On Windows, explicitly select the same interpreter for installation and execution:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the data workflow

Run from the repository root, in this order:

```powershell
python scripts/audit_inventory.py
python scripts/detect_data_issues.py
python scripts/match_inventory.py
python scripts/clean_inventory.py
```

Generated outputs:
- `data/data_quality_issues.csv`
- `data/cleaned_inventory.csv`
- `data/inventory_match_candidates.csv`
- `docs/cleaning_assumptions.md`

The audit uses a fixed date in `scripts/detect_data_issues.py` for reproducibility. Update it deliberately when rerunning the audit for a different assessment date. Matching reads the immutable raw CSV; cleaning then consumes both the issue register and match-candidate output.

## Run publisher seller-file verification

```powershell
python scripts/verify_sellers.py
# Optional, slower: validate seller IDs against each ad system's sellers.json
python scripts/verify_sellers.py --validate-sellers-json --timeout 5
```

The default run fetches configured publisher `ads.txt` and `app-ads.txt` locations, records HTTP/fetch outcomes and parses DIRECT/RESELLER declarations. It does **not** fetch `sellers.json`. Use the optional `--validate-sellers-json` flag to validate seller IDs. Each ad-system domain's `sellers.json` is fetched and indexed at most once, then reused for all declarations from that domain. Google uses its published storage URL; other ad systems are checked at `/sellers.json`. Outputs are written under `data/publisher_verification/`.

**Important limitations:** The crawler is a collection and cross-checking aid, not an authorisation certificate. The Google endpoint is explicitly mapped; other ad systems use the standard `/sellers.json` path and may need a documented endpoint override. A missing or inaccessible file is not proof that a publisher has no authorised sellers. The optional sellers.json pass may still be slow because it checks distinct ad-system domains, and some endpoints may block automated requests. A domain-level declaration does not prove authorisation for a specific package, app, CTV device, geography or deal. Inspect the retrieved files and validate the exact inventory/deal with publisher ad operations.

## Key design decisions

1. Preserve all original source rows and values.
2. Keep proposed corrections separate from source data, with evidence and confidence.
3. Do not auto-merge potential duplicate records.
4. Do not invent FX rates or infer missing geography.
5. Treat daily-to-monthly impressions as an estimate, not a delivery commitment.
6. Keep source-offer pricing and impressions separate to avoid double-counting overlapping supply.
7. Do not mark an offer sellable without inventory-level authorisation, availability and deal evidence.

## Documentation

| Document | Purpose |
|---|---|
| `docs/final_submission.md` | Main Builder submission |
| `docs/part1_data_diagnosis.md` | Data-quality findings and impact ranking |
| `docs/canonical_model.md` | Entities, relationships, matching and metrics |
| `docs/part3_public_verification.md` | Publisher identity and seller evidence |
| `docs/part4_product_thinking.md` | Search result, partner questions and first feature |
| `docs/matching_poc.md` | Matching method and limitations |
| `docs/cleaning_assumptions.md` | Cleaning rules and assumptions |

## Limitations

- The supplied dataset is synthetic and contains 16 records.
- Candidate matches are not confirmed duplicates.
- Matching scores are heuristics, not probabilities.
- Public identity evidence and seller declarations do not prove inventory-level authorisation.
- Production use requires stable external identifiers, verified seller/deal paths, refreshed availability and source provenance.

## Author

Vaidya Dandriyal
