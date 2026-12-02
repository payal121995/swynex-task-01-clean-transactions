# Swynex Technologies — Data Analyst Internship
## Task 01: Clean Transaction Records

### 1. Overview
This project cleans simulated retail transaction records (`retail-sales-raw.csv`) for a retail profitability analysis workflow. All data is synthetic and intended strictly for internship practice.

### 2. Tools & Environment
- **Language:** Python 3.x (`pandas`, `numpy`)
- **Editor & Version Control:** VS Code, GitHub Desktop, GitHub
- **Input Dataset:** `retail-sales-raw.csv` (525 rows, 8 columns: `order_id`, `date`, `region`, `category`, `quantity`, `unit_price`, `unit_cost`, `returned`)

### 3. Original-to-Output Workflow
1. **Preserve Raw Input:** Keep `retail-sales-raw.csv` unmodified as the source of truth.
2. **Exact Duplicate Removal:** Remove exact duplicate rows while keeping the first occurrence (`keep='first'`). Distinct transactions are never deleted solely because amounts or prices match.
   - `525` raw rows − `25` exact duplicates = `500` unique rows.
3. **Strict Date Parsing & Quarantine:** Parse `date` strictly using `YYYY-MM-DD` (`errors='coerce'`) and check for missing `unit_price`. Any row failing either rule is routed to `quality_log.csv` with an explicit `quarantine_reason`:
   - `10` rows with invalid dates (`invalid_date`)
   - `8` rows with missing `unit_price` (`missing_unit_price`)
   - `1` row with both (`invalid_date;missing_unit_price`)
   - Total quarantined: `17` rows; remaining valid rows: `483`.
4. **Label Standardization:** Trim leading/trailing whitespace and standardize casing on `category` (`Home`, `Office`, `Electronics`, `Accessories`).
5. **Revenue Calculation (`gross_sales`):** Compute `gross_sales = quantity * unit_price` for valid non-returned records (`returned == 0`, `444` rows, totaling `699,180.0`). Valid returned records (`returned == 1`, `39` rows) remain flagged and are excluded from active non-returned gross sales.
6. **Row Reconciliation:**
   - `483` valid rows (`444` non-returned + `39` returned) + `17` quarantined rows + `25` exact duplicates = `525` raw rows.

### 4. Repository Files
- `retail-sales-raw.csv` — Original untouched input dataset (525 records)
- `clean_transactions.py` — Reproducible Python cleaning script
- `cleaned_transactions.csv` — Cleaned valid transaction dataset (483 records)
- `quality_log.csv` — Quarantined records with `quarantine_reason` (17 records)
- `validation-template.csv` — Executed test cases (`T01`–`T03`) with expected vs. observed results and evidence
- `README.md` — Project documentation, assumptions, setup, and limitations

### 5. Setup & Reproduction Steps
1. Open the project folder in VS Code.
2. Ensure Python 3 with `pandas` and `numpy` installed (`pip install pandas numpy`).
3. Run the cleaning pipeline from the terminal:
   ```bash
   python clean_transactions.py
   ```
4. Inspect `cleaned_transactions.csv`, `quality_log.csv`, and `validation-template.csv`.

### 6. Assumptions & Limitations
- **Assumptions:** Exact duplicates represent accidental duplicate log entries and the first occurrence is authoritative; returned transactions (`returned == 1`) should not contribute to active non-returned `gross_sales`.
- **Limitations:** Quarantined rows (`17` records) cannot be included in revenue totals without upstream source correction of invalid dates or missing unit prices.
