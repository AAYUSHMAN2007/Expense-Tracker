"""
Project 9: Personal Expense Tracker and Budget Dashboard
Run: python src/expense_analysis.py
Input: data/raw/expenses.csv and data/raw/monthly_budgets.csv
Output: data/processed/cleaned_expenses.csv, category_summary.csv, monthly_summary.csv,
        budget_status.csv, and logs/data_quality_report.txt
"""
import argparse
import logging
from pathlib import Path
import pandas as pd


def resolve_project_root() -> Path:
    """Resolve repository root whether run from root or src/."""
    script_dir = Path(__file__).resolve().parent
    if (script_dir.parent / "data").exists():
        return script_dir.parent
    return script_dir


def run_analysis(
    expenses_path: Path | None = None,
    budgets_path: Path | None = None,
    output_dir: Path | None = None,
    logs_dir: Path | None = None,
) -> dict:
    """Clean transaction data, compute summaries, and evaluate monthly budgets."""
    root = resolve_project_root()
    data_raw = root / "data" / "raw"
    out_dir = output_dir or (root / "data" / "processed")
    log_dir = logs_dir or (root / "logs")

    out_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_dir / "pipeline.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )

    exp_file = expenses_path or (data_raw / "expenses.csv")
    bud_file = budgets_path or (data_raw / "monthly_budgets.csv")

    expenses = pd.read_csv(exp_file)
    budgets = pd.read_csv(bud_file)

    required = ["transaction_id", "transaction_date", "category", "amount", "transaction_type"]
    missing_cols = [c for c in required if c not in expenses.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    before = len(expenses)
    duplicate_count = int(expenses["transaction_id"].duplicated().sum())
    expenses = expenses.drop_duplicates(subset=["transaction_id"]).copy()

    expenses["transaction_date"] = pd.to_datetime(expenses["transaction_date"], errors="coerce")
    invalid_dates = int(expenses["transaction_date"].isna().sum())
    expenses = expenses.dropna(subset=["transaction_date", "amount", "category"])

    expenses["amount"] = pd.to_numeric(expenses["amount"], errors="coerce")
    expenses = expenses.dropna(subset=["amount"])
    negative_amounts = int((expenses["amount"] < 0).sum())
    expenses = expenses[expenses["amount"] >= 0].copy()

    expenses["category"] = expenses["category"].fillna("Others").str.strip().str.title()
    expenses["transaction_type"] = (
        expenses["transaction_type"].fillna("EXPENSE").str.upper().str.strip()
    )
    expenses.loc[
        ~expenses["transaction_type"].isin(["EXPENSE", "REFUND"]), "transaction_type"
    ] = "EXPENSE"

    expenses["signed_amount"] = expenses["amount"].where(
        expenses["transaction_type"] == "EXPENSE", -expenses["amount"]
    )
    expenses["month"] = expenses["transaction_date"].dt.to_period("M").astype(str)
    expenses["year"] = expenses["transaction_date"].dt.year
    expenses["month_number"] = expenses["transaction_date"].dt.month

    category_summary = expenses.groupby("category", as_index=False).agg(
        transaction_count=("transaction_id", "count"),
        gross_expense=(
            "amount",
            lambda s: s[expenses.loc[s.index, "transaction_type"].eq("EXPENSE")].sum(),
        ),
        refunds=(
            "amount",
            lambda s: s[expenses.loc[s.index, "transaction_type"].eq("REFUND")].sum(),
        ),
        net_spend=("signed_amount", "sum"),
    )

    monthly_summary = expenses.groupby("month", as_index=False).agg(
        net_spend=("signed_amount", "sum"),
        transaction_count=("transaction_id", "count"),
    )

    monthly_category = expenses.groupby(["month", "category"], as_index=False).agg(
        net_spend=("signed_amount", "sum")
    )
    budget_status = monthly_category.merge(budgets, on="category", how="left")
    budget_status["monthly_budget"] = budget_status["monthly_budget"].fillna(0)
    budget_status["budget_variance"] = (
        budget_status["monthly_budget"] - budget_status["net_spend"]
    )
    budget_status["budget_status"] = budget_status.apply(
        lambda r: "OVER BUDGET" if r["net_spend"] > r["monthly_budget"] else "WITHIN BUDGET",
        axis=1,
    )

    expenses.to_csv(out_dir / "cleaned_expenses.csv", index=False)
    category_summary.to_csv(out_dir / "category_summary.csv", index=False)
    monthly_summary.to_csv(out_dir / "monthly_summary.csv", index=False)
    budget_status.to_csv(out_dir / "budget_status.csv", index=False)

    dq_report_path = log_dir / "data_quality_report.txt"
    with open(dq_report_path, "w", encoding="utf-8") as f:
        f.write("DATA QUALITY REPORT\n")
        f.write(f"Rows received: {before}\n")
        f.write(f"Duplicate transaction IDs removed: {duplicate_count}\n")
        f.write(f"Rows with invalid dates removed: {invalid_dates}\n")
        f.write(f"Negative amount rows removed: {negative_amounts}\n")
        f.write(f"Rows retained: {len(expenses)}\n")
        f.write(
            f"Uncategorised rows after standardisation: {(expenses['category'].eq('Others')).sum()}\n"
        )
        f.write("Refunds are treated as negative values in net spending.\n")

    gross_total = round(
        float(expenses.loc[expenses["transaction_type"] == "EXPENSE", "amount"].sum()), 2
    )
    refund_total = round(
        float(expenses.loc[expenses["transaction_type"] == "REFUND", "amount"].sum()), 2
    )
    net_total = round(float(expenses["signed_amount"].sum()), 2)

    logging.info("Analysis complete. Processed files saved in: %s", out_dir)
    logging.info("Gross expense: %.2f | Refunds: %.2f | Net spending: %.2f", gross_total, refund_total, net_total)

    return {
        "rows_received": before,
        "rows_retained": len(expenses),
        "duplicate_count": duplicate_count,
        "invalid_dates": invalid_dates,
        "negative_amounts": negative_amounts,
        "gross_expense": gross_total,
        "refund_total": refund_total,
        "net_spending": net_total,
        "output_dir": str(out_dir),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Personal Expense Tracker ETL & Analysis")
    parser.add_argument("--sample", action="store_true", help="Run on data/sample/ instead of data/raw/")
    args = parser.parse_args()

    root = resolve_project_root()
    if args.sample:
        run_analysis(
            expenses_path=root / "data" / "sample" / "sample_expenses.csv",
            budgets_path=root / "data" / "sample" / "sample_monthly_budgets.csv",
        )
    else:
        run_analysis()


if __name__ == "__main__":
    main()
