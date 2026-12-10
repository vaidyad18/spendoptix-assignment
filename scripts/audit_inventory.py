from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "raw_inventory.csv"

df = pd.read_csv(INPUT_FILE)

print("\n========== DATASET OVERVIEW ==========")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))

print("\n========== COLUMN INFORMATION ==========")
print(df.info())

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== DUPLICATE ROWS ==========")
print(df[df.duplicated(keep=False)])

print("\n========== UNIQUE VALUES ==========")

columns_to_check = [
    "source",
    "publisher",
    "app_or_channel",
    "platform_type",
    "language",
    "geo",
    "currency",
    "impr_period"
]

for column in columns_to_check:
    print(f"\n{column}:")
    print(df[column].value_counts(dropna=False))

print("\n========== CPM SUMMARY ==========")
print(df[["floor_cpm", "avg_cpm"]].describe())

print("\n========== IMPRESSION SUMMARY ==========")
print(df["est_impressions"].describe())

print("\n========== DATASET PREVIEW ==========")
print(df.to_string(index=False))
