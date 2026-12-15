# Power BI DAX Measures & Dashboard Specification

## Core DAX Measures (Expenses Table)

```dax
Net Spend =
SUMX(
    Expenses,
    IF(Expenses[transaction_type] = "EXPENSE", Expenses[amount], -Expenses[amount])
)

Total Expenses =
CALCULATE(SUM(Expenses[amount]), Expenses[transaction_type] = "EXPENSE")

Total Refunds =
CALCULATE(SUM(Expenses[amount]), Expenses[transaction_type] = "REFUND")

Transaction Count =
COUNTROWS(Expenses)

Average Expense =
DIVIDE([Total Expenses], [Transaction Count], 0)

Budget Amount =
SUM(Monthly_Budgets[monthly_budget])

Budget Variance =
[Budget Amount] - [Net Spend]

Budget Status =
IF([Net Spend] > [Budget Amount], "Over Budget", "Within Budget")

Over Budget Categories =
COUNTROWS(
    FILTER(
        VALUES(Expenses[category]),
        CALCULATE([Net Spend]) > CALCULATE([Budget Amount])
    )
)
```

## Report Layout
- **Page 1 — Overview:** KPI cards (`Net Spend`, `Total Expenses`, `Total Refunds`, `Transaction Count`), Line chart (`Net Spend by Month`), Donut chart (`Net Spend by Category`), Bar chart (`Net Spend by Payment Method`), Slicers (`Year`, `Month`, `Category`, `Payment Method`).
- **Page 2 — Budget Monitoring:** Clustered column chart (`Net Spend vs Budget by Category`), Matrix/Table (`Month`, `Category`, `Net Spend`, `Budget Amount`, `Budget Variance`, `Budget Status`), KPI card (`Over Budget Categories`), Slicers (`Month`, `Category`).
- **Page 3 — Transaction Details:** Detailed ledger (`Date`, `Category`, `Subcategory`, `Merchant`, `Amount`, `Type`, `Payment Method`), Slicers (`Date`, `Category`, `Transaction Type`).
