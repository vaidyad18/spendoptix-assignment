# SpendOptix | Inventory Data Quality & Product Thinking

A data-quality audit and product proposal for SpendOptix's inventory discovery platform, developed as part of the Junior Product Manager (Builder) take-home assignment.

## Project Overview

The project focuses on improving the reliability of advertising inventory data before it is exposed to media planners.

It includes:
- Automated inventory data auditing.
- Data-quality issue detection and prioritisation.
- Conservative data cleaning and normalisation.
- Potential duplicate inventory detection.
- A proposed canonical inventory data model.
- Public publisher and inventory verification.
- Product recommendations for inventory discovery.

## Tech Stack

- Python
- Pandas
- CSV
- Markdown

## Project Structure

```text
spendoptix-assignment/
│
├── data/
│   ├── raw_inventory.csv
│   ├── cleaned_inventory.csv
│   ├── data_quality_issues.csv
│   └── inventory_match_candidates.csv
│
├── scripts/
│   ├── audit_inventory.py
│   ├── detect_data_issues.py
│   ├── clean_inventory.py
│   └── match_inventory.py
│
├── docs/
│   ├── final_submission.md
│   ├── part1_data_diagnosis.md
│   ├── canonical_model.md
│   ├── part3_public_verification.md
│   ├── part4_product_thinking.md
│   ├── matching_poc.md
│   └── cleaning_assumptions.md
│
└── README.md
```

## Setup

Clone the repository:

```bash
git clone https://github.com/vaidyad18/spendoptix-assignment.git
cd spendoptix-assignment
```

Install dependencies:

```bash
pip install pandas
```

## Running the Scripts

Run the scripts from the project root in the following order:

```bash
python scripts/audit_inventory.py
python scripts/detect_data_issues.py
python scripts/clean_inventory.py
python scripts/match_inventory.py
```

The scripts analyse the raw inventory dataset and generate audit findings, cleaned inventory data, and potential duplicate-match candidates.

**Note:** Generated output paths should point to the `data/` directory. Check the output path configuration in each script before execution.

## Key Design Decisions

1. Original source records are preserved.
2. Potential duplicates are flagged rather than automatically merged.
3. Currency conversion is not performed without a documented exchange rate and date.
4. Impression periods are normalised while retaining original values.
5. Ambiguous inventory attributes require verification.
6. Matching scores are heuristic signals, not probabilities.

## Documentation

| Document | Description |
|---|---|
| `final_submission.md` | Main assignment response |
| `part1_data_diagnosis.md` | Data-quality findings and prioritisation |
| `canonical_model.md` | Proposed entities, relationships, and matching strategy |
| `part3_public_verification.md` | Public publisher verification |
| `part4_product_thinking.md` | Search experience and product recommendations |
| `matching_poc.md` | Duplicate matching POC methodology |
| `cleaning_assumptions.md` | Cleaning rules and assumptions |

## Limitations

- The dataset is a synthetic sample of 16 records.
- Duplicate matches require human verification.
- Matching scores are heuristic and not statistically calibrated.
- Public publisher information does not independently prove inventory-level authorisation.
- Production deployment would require stable inventory identifiers, verified supply relationships, and ongoing data-quality monitoring.

## Author

Vaidya Dandriyal
