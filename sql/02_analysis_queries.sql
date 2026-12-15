-- Project 9: Core analytical SQL queries

-- 1. Monthly net spending (refunds reduce net spending)
SELECT TO_CHAR(transaction_date, 'YYYY-MM') AS month,
       SUM(CASE WHEN transaction_type='EXPENSE' THEN amount ELSE -amount END) AS net_spend
FROM expenses
GROUP BY TO_CHAR(transaction_date, 'YYYY-MM')
ORDER BY month;

-- 2. Category-wise spending
SELECT category,
       SUM(CASE WHEN transaction_type='EXPENSE' THEN amount ELSE -amount END) AS net_spend
FROM expenses
GROUP BY category
ORDER BY net_spend DESC;

-- 3. Monthly category spending compared with budget
SELECT TO_CHAR(e.transaction_date, 'YYYY-MM') AS month,
       e.category,
       SUM(CASE WHEN e.transaction_type='EXPENSE' THEN e.amount ELSE -e.amount END) AS net_spend,
       b.monthly_budget,
       SUM(CASE WHEN e.transaction_type='EXPENSE' THEN e.amount ELSE -e.amount END)
         - b.monthly_budget AS amount_over_budget
FROM expenses e
LEFT JOIN monthly_budgets b ON b.category = e.category
GROUP BY TO_CHAR(e.transaction_date, 'YYYY-MM'), e.category, b.monthly_budget
ORDER BY month, net_spend DESC;

-- 4. Payment method usage
SELECT payment_method, COUNT(*) AS transaction_count, SUM(amount) AS gross_amount
FROM expenses
GROUP BY payment_method
ORDER BY gross_amount DESC;

-- 5. Largest 10 expense transactions (refunds excluded)
SELECT *
FROM (
    SELECT transaction_id, transaction_date, category, merchant, amount,
           ROW_NUMBER() OVER (ORDER BY amount DESC) AS rn
    FROM expenses
    WHERE transaction_type = 'EXPENSE'
)
WHERE rn <= 10
ORDER BY amount DESC;

-- 6. Data quality checks
SELECT COUNT(*) AS total_rows,
       COUNT(DISTINCT transaction_id) AS unique_transactions,
       SUM(CASE WHEN amount < 0 THEN 1 ELSE 0 END) AS negative_amount_rows
FROM expenses;
