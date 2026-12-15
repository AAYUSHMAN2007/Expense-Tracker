# Personal Expense Tracker & Budget Dashboard (Project No. 9)

**Author / Developer:** Aayushmann Negi  
**GitHub Repository:** https://github.com/AAYUSHMAN2007/Expense-Tracker.git

An end-to-end personal finance data analytics workflow combining **Python (`pandas`)** data cleaning and budget analysis, **Oracle SQL / PL/SQL** relational storage and budget enforcement, **Microsoft Excel** summary sheets, and **Microsoft Power BI Desktop** interactive reporting.

> **Dataset Notice:** The datasets included in `data/raw/` and `data/sample/` are **synthetic demonstration data** covering calendar year 2025 (1,000 transactions across 8 budget categories) and are intended strictly for academic and portfolio demonstration.

---

## Repository Structure

```text
Expense-Tracker/
├── app.py                                       # Primary application entry point
├── main.py                                      # Alternative CLI entry point
├── requirements.txt                             # Reproducible Python dependencies
├── .gitignore                                   # Excludes caches, virtualenvs, secrets, & temp files
├── .env.example                                 # Environment variable template for Oracle DB config
├── README.md                                    # Project overview, setup, and execution guide
├── src/
│   ├── __init__.py
│   └── expense_analysis.py                      # Core ETL, refund handling, & budget variance script
├── data/
│   ├── raw/
│   │   ├── expenses.csv                         # Original 1,000 synthetic 2025 transactions
│   │   └── monthly_budgets.csv                  # 8 category-level monthly budget thresholds
│   ├── processed/
│   │   ├── cleaned_expenses.csv                 # Standardized 13-column ledger with signed_amount
│   │   ├── category_summary.csv                 # Gross spend, refunds, & net spend per category
│   │   ├── monthly_summary.csv                  # Monthly net spending & transaction volume
│   │   └── budget_status.csv                    # 96 month-category budget variance evaluations
│   └── sample/
│       ├── sample_expenses.csv                  # Lightweight 25-row synthetic sample dataset
│       └── sample_monthly_budgets.csv           # Sample budget thresholds for quick verification
├── sql/
│   ├── 01_create_tables.sql                     # Oracle DDL schema & constraints (EXPENSES, MONTHLY_BUDGETS)
│   ├── 02_analysis_queries.sql                  # 6 analytical SQL queries (monthly, category, top-10, DQ)
│   └── 03_budget_check_procedure.sql            # PL/SQL stored procedure (check_monthly_budget)
├── notebooks/
│   └── expense_tracker_analysis.ipynb           # Exploratory & verification notebook
├── power bi/
│   └── Personal_Expense_Tracker.pdf             # Exported Power BI report snapshot
├── tests/
│   ├── __init__.py
│   └── test_expense_analysis.py                 # Automated unit & SQL-parity tests (unittest)
├── reports/
│   ├── Aayushmann_Negi_Expense_Tracker_Project_Report.docx
│   ├── Aayushmann_Negi_Expense_Tracker_Project_Report.pdf
│   ├── Expense_Tracker_Project_Report.docx
│   ├── Expense_Tracker_Project_Report.pdf
│   ├── Expense_Tracker_Data_and_Analysis.xlsx   # Multi-sheet Excel workbook (7 tabs)
│   └── figures/                                 # Analytical charts (PNG)
├── docs/
│   ├── powerbi_dax_measures.md                  # Power BI DAX formulas & 3-page dashboard blueprint
│   ├── Reference_Project_Report.pdf             # Original reference brief
│   └── Reference_Source_Code_and_SQL.docx       # Original source & SQL reference archive
├── documentation/                               # Mirrored project documentation files
├── screenshots/
│   └── Personal_Expense_Tracker_PowerBI.pdf     # Exported Power BI report snapshot
└── logs/
    ├── data_quality_report.txt                  # Automated row retention & validation audit
    └── pipeline.log                             # Timestamped execution log
```

---

## Key Verified Metrics (2025 Dataset)

| Metric | Verified Value | Notes |
| :--- | :---: | :--- |
| **Input Transactions** | `1,000` | `2025-01-01` to `2025-12-31` |
| **Rows Retained After Cleaning** | `1,000` | `0` duplicate IDs, `0` invalid dates, `0` negative raw amounts |
| **Budget Categories** | `8` | Bills, Education, Entertainment, Food, Health, Others, Shopping, Travel |
| **Gross Expense Total** | `1,724,263.07` | Sum of `967` `EXPENSE` records |
| **Refund Total** | `32,191.32` | Sum of `33` `REFUND` records |
| **Net Spending** | `1,692,071.75` | `Gross Expense - Refund Total` (`SUM(signed_amount)`) |
| **Monthly Budget Evaluations** | `96` | `89` `OVER BUDGET` vs. `7` `WITHIN BUDGET` category-months |

---

## Quickstart & Installation

```bash
git clone https://github.com/AAYUSHMAN2007/Expense-Tracker.git
cd Expense-Tracker
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt
python app.py
python -m unittest discover -s tests -v
```
