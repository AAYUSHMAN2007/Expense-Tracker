"""
Application Entry Point for Personal Expense Tracker (Project No. 9).
Usage:
    python main.py           # Run full 1,000-row dataset analysis
    python main.py --sample  # Run lightweight 25-row sample dataset analysis
"""
from src.expense_analysis import main

if __name__ == "__main__":
    main()
