"""
Automated Unit & Integration Tests for Personal Expense Tracker (Project No. 9).
Validates data cleaning, refund sign inversion, budget status classification,
and SQLite/Oracle-compatible analytical query parity.
"""
import sqlite3
import unittest
from pathlib import Path
import pandas as pd
from src.expense_analysis import run_analysis, resolve_project_root


class TestExpenseAnalysisPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = resolve_project_root()
        cls.tmp_out = cls.root / "tests" / "_tmp_out"
        cls.tmp_logs = cls.root / "tests" / "_tmp_logs"
        cls.metrics = run_analysis(output_dir=cls.tmp_out, logs_dir=cls.tmp_logs)

    @classmethod
    def tearDownClass(cls):
        for folder in (cls.tmp_out, cls.tmp_logs):
            if folder.exists():
                for f in folder.iterdir():
                    f.unlink()
                folder.rmdir()

    def test_row_retention_and_quality(self):
        self.assertEqual(self.metrics["rows_received"], 1000)
        self.assertEqual(self.metrics["rows_retained"], 1000)
        self.assertEqual(self.metrics["duplicate_count"], 0)
        self.assertEqual(self.metrics["invalid_dates"], 0)
        self.assertEqual(self.metrics["negative_amounts"], 0)

    def test_financial_totals_match_verified_baseline(self):
        self.assertAlmostEqual(self.metrics["gross_expense"], 1724263.07, places=2)
        self.assertAlmostEqual(self.metrics["refund_total"], 32191.32, places=2)
        self.assertAlmostEqual(self.metrics["net_spending"], 1692071.75, places=2)

    def test_refund_signed_amount_logic(self):
        df = pd.read_csv(self.tmp_out / "cleaned_expenses.csv")
        refunds = df[df["transaction_type"] == "REFUND"]
        expenses = df[df["transaction_type"] == "EXPENSE"]
        self.assertEqual(len(refunds), 33)
        self.assertEqual(len(expenses), 967)
        self.assertTrue((refunds["signed_amount"] < 0).all())
        self.assertTrue((expenses["signed_amount"] > 0).all())

    def test_category_and_budget_summaries(self):
        cat_df = pd.read_csv(self.tmp_out / "category_summary.csv")
        bud_df = pd.read_csv(self.tmp_out / "budget_status.csv")
        self.assertEqual(len(cat_df), 8)
        self.assertEqual(len(bud_df), 96)
        self.assertEqual((bud_df["budget_status"] == "OVER BUDGET").sum(), 89)
        self.assertEqual((bud_df["budget_status"] == "WITHIN BUDGET").sum(), 7)

    def test_sql_logic_parity_in_sqlite(self):
        raw_exp = pd.read_csv(self.root / "data" / "raw" / "expenses.csv")
        raw_bud = pd.read_csv(self.root / "data" / "raw" / "monthly_budgets.csv")
        conn = sqlite3.connect(":memory:")
        raw_exp.to_sql("expenses", conn, index=False)
        raw_bud.to_sql("monthly_budgets", conn, index=False)

        q_net = """
            SELECT ROUND(SUM(CASE WHEN transaction_type='EXPENSE' THEN amount ELSE -amount END), 2)
            FROM expenses
        """
        sql_net = conn.execute(q_net).fetchone()[0]
        self.assertAlmostEqual(sql_net, 1692071.75, places=2)

        q_cat = """
            SELECT category, ROUND(SUM(CASE WHEN transaction_type='EXPENSE' THEN amount ELSE -amount END), 2) AS net_spend
            FROM expenses GROUP BY category ORDER BY net_spend DESC
        """
        top_cat, top_val = conn.execute(q_cat).fetchone()
        self.assertEqual(top_cat, "Shopping")
        self.assertAlmostEqual(top_val, 629674.47, places=2)
        conn.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
