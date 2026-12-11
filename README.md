# SpendOptix | Inventory Data Quality & Product Proposal

A reproducible data-quality audit, conservative inventory-cleaning workflow, candidate-matching POC, publisher seller-file verification workflow, and product proposal for the Junior Product Manager (Builder) take-home assignment.

## Start here

**[Read the final submission](docs/final_submission.md)**

The final submission is the concise reviewer-facing document. Supporting analysis, schema details, evidence, assumptions and implementation notes are linked below. The assignment asks for a written document of no more than three pages, excluding appendix; the supporting files are supplementary.

## Repository structure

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
│   └── publisher_verification/
│       ├── file_fetch_results.csv
│       ├── seller_declarations.csv
│       └── retrieved publisher files
├── docs/
│   ├── final_submission.md
│   ├── data_quality_and_cleaning.md
│   ├── canonical_data_model.md
│   ├── publisher_verification.md
│   ├── product_proposal.md
│   ├── inventory_matching_method.md
│   └── cleaning_assumptions.md
├── scripts/
│   ├── audit_inventory.py
│   ├── detect_data_issues.py
│   ├── match_inventory.py
│   ├── clean_inventory.py
│   └── verify_sellers.py
├── requirements.txt
└── README.md
```

## Supporting documentation

| Document | What it contains |
|---|---|
| [Final submission](docs/final_submission.md) | Concise response to the assignment |
| [Data quality and cleaning](docs/data_quality_and_cleaning.md) | Issue register, business impact, top-five ranking and cleaning decisions |
| [Canonical data model](docs/canonical_data_model.md) | Entities, relationships, schema, matching signals and quality metrics |
| [Publisher verification](docs/publisher_verification.md) | Public identity research, ads.txt/app-ads.txt and sellers.json findings, limitations and sources |
| [Product proposal](docs/product_proposal.md) | Planner search scenario, partner questions and first feature |
| [Inventory matching method](docs/inventory_matching_method.md) | Matching POC approach, candidate pairs and limitations |
| [Cleaning assumptions](docs/cleaning_assumptions.md) | Field-level assumptions, evidence-backed suggestions and sellability rules |

## Setup

Use Python 3.12 or later. On Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Reproduce the inventory workflow

Run commands from the repository root, in this order:

```powershell
python scripts/audit_inventory.py
python scripts/detect_data_issues.py
python scripts/match_inventory.py
python scripts/clean_inventory.py
```

Generated outputs:

- `data/data_quality_issues.csv`
- `data/inventory_match_candidates.csv`
- `data/cleaned_inventory.csv`
- `docs/cleaning_assumptions.md`

The audit uses a fixed reference date in `scripts/detect_data_issues.py` for reproducibility. Update it deliberately before rerunning for a different assessment date. Matching reads the raw source CSV and produces candidate pairs for human review. Cleaning consumes the issue register and match-candidate output.

## Reproduce publisher seller-file verification

```powershell
# Fetch configured publisher ads.txt/app-ads.txt files and parse declarations
python scripts/verify_sellers.py

# Optional: cross-check seller IDs against sellers.json
python scripts/verify_sellers.py --validate-sellers-json --timeout 5
```

Outputs are written under `data/publisher_verification/`. **Before submission, rerun the optional validation command and commit the refreshed CSV outputs** so the checked-in evidence matches the validation results summarized in the documentation. The currently tracked CSV snapshot predates the latest sellers.json validation run.

- `file_fetch_results.csv`
- `seller_declarations.csv`
- Retrieved publisher text files where available

The default mode collects publisher files and parses DIRECT/RESELLER declarations. The optional flag checks seller IDs against sellers.json, fetching each distinct ad-system domain once and reusing the response. After the latest run, refresh the two generated CSVs in Git: Google uses its published sellers.json endpoint; other ad systems are checked at the standard `/sellers.json` path and may require a documented endpoint override.

```powershell
git add data/publisher_verification/file_fetch_results.csv data/publisher_verification/seller_declarations.csv
git commit -m "Refresh publisher seller verification results"
git push origin main
```

**Interpretation limits:** A sellers.json match identifies a seller account; it does not prove that a declaration applies to a particular package, app, device, geography, CTV placement or deal. A 403, 404, timeout or parsing error means the file could not be verified by this crawler, not that the publisher has no authorised sellers. Inspect the outputs and confirm the exact supply path with publisher ad operations before activation.

## Key decisions

1. Preserve every original source row and source value.
2. Store normalization and suggested corrections separately, with evidence and confidence.
3. Generate candidate matches for human review; do not auto-merge.
4. Do not invent FX rates or infer missing geography.
5. Treat daily-to-monthly impressions as an estimate, not a delivery commitment.
6. Keep source-offer pricing and impressions separate to avoid double-counting overlapping supply.
7. Do not mark an offer sellable without inventory-level authorisation, current availability and deal evidence.

## Scope and limitations

- The supplied dataset is a 16-record sample; findings are not estimates of the full catalogue.
- Candidate matches are not confirmed duplicates. Scores are heuristics, not probabilities.
- Public identity evidence and domain-level seller declarations do not prove inventory-level authorisation.
- Production use requires stable external identifiers, verified seller/deal paths, refreshed availability and source provenance.

## Author

Vaidya Dandriyal
