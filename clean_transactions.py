from pathlib import Path
import numpy as np
import pandas as pd

RAW_PATH = Path("retail-sales-raw.csv")
CLEAN_OUT_PATH = Path("cleaned_transactions.csv")
QUARANTINE_OUT_PATH = Path("quality_log.csv")
SUMMARY_OUT_PATH = Path("reconciliation_summary.csv")


def clean_transactions(raw_path: Path = RAW_PATH) -> dict:
  if not raw_path.exists():
    raise FileNotFoundError(f"Input file not found: {raw_path}")

  df = pd.read_csv(raw_path, dtype={"order_id": str})
  if df.empty:
    summary = {
        "raw_rows": 0,
        "exact_duplicates_removed": 0,
        "rows_after_dedup": 0,
        "quarantined_rows": 0,
        "valid_rows": 0,
        "valid_non_returned_rows": 0,
        "valid_returned_rows": 0,
        "total_gross_sales_non_returned": 0.0,
    }
    pd.DataFrame([summary]).to_csv(SUMMARY_OUT_PATH, index=False)
    return summary

  raw_count = len(df)

  # 1. Remove exact duplicates, keeping first occurrence
  dedup_df = df.drop_duplicates(keep="first").copy()
  dup_removed = raw_count - len(dedup_df)

  # 2. Strict date parsing and quarantine invalid dates or missing unit_price
  parsed_dates = pd.to_datetime(
      dedup_df["date"], format="%Y-%m-%d", errors="coerce"
  )
  invalid_date_mask = parsed_dates.isna()
  missing_price_mask = dedup_df["unit_price"].isna()
  quarantine_mask = invalid_date_mask | missing_price_mask

  quarantine_df = dedup_df[quarantine_mask].copy()
  quarantine_df["quarantine_reason"] = np.where(
      invalid_date_mask[quarantine_mask] & missing_price_mask[quarantine_mask],
      "invalid_date;missing_unit_price",
      np.where(
          invalid_date_mask[quarantine_mask],
          "invalid_date",
          "missing_unit_price",
      ),
  )

  clean_df = dedup_df[~quarantine_mask].copy()
  clean_df["date"] = parsed_dates[~quarantine_mask].dt.strftime("%Y-%m-%d")

  # 3. Trim whitespace and standardize category casing
  clean_df["category"] = clean_df["category"].astype(str).str.strip().str.title()
  clean_df["region"] = clean_df["region"].astype(str).str.strip()
  clean_df["order_id"] = clean_df["order_id"].astype(str).str.strip()

  # 4. Calculate gross_sales for valid non-returned rows (returned == 0)
  clean_df["gross_sales"] = np.where(
      clean_df["returned"] == 0,
      clean_df["quantity"] * clean_df["unit_price"],
      np.nan,
  )

  clean_df.to_csv(CLEAN_OUT_PATH, index=False)
  quarantine_df.to_csv(QUARANTINE_OUT_PATH, index=False)

  non_returned_count = int((clean_df["returned"] == 0).sum())
  returned_count = int((clean_df["returned"] == 1).sum())
  gross_sales_total = float(
      clean_df.loc[clean_df["returned"] == 0, "gross_sales"].sum()
  )

  summary = {
      "raw_rows": raw_count,
      "exact_duplicates_removed": dup_removed,
      "rows_after_dedup": len(dedup_df),
      "quarantined_rows": len(quarantine_df),
      "valid_rows": len(clean_df),
      "valid_non_returned_rows": non_returned_count,
      "valid_returned_rows": returned_count,
      "total_gross_sales_non_returned": gross_sales_total,
  }
  pd.DataFrame([summary]).to_csv(SUMMARY_OUT_PATH, index=False)
  return summary


if __name__ == "__main__":
  result = clean_transactions()
  for k, v in result.items():
    print(f"{k}: {v}")
