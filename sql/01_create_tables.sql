-- Project 9: Oracle SQL schema
CREATE TABLE expenses (
    transaction_id   VARCHAR2(20) PRIMARY KEY,
    transaction_date DATE NOT NULL,
    category         VARCHAR2(50) NOT NULL,
    subcategory      VARCHAR2(60),
    merchant         VARCHAR2(100),
    amount           NUMBER(12,2) NOT NULL CHECK (amount >= 0),
    transaction_type VARCHAR2(10) DEFAULT 'EXPENSE' NOT NULL
                     CHECK (transaction_type IN ('EXPENSE','REFUND')),
    payment_method   VARCHAR2(30),
    description      VARCHAR2(250)
);

CREATE TABLE monthly_budgets (
    category       VARCHAR2(50) PRIMARY KEY,
    monthly_budget NUMBER(12,2) NOT NULL CHECK (monthly_budget >= 0)
);

-- Load the supplied CSV files using Oracle SQL Developer:
-- Right-click table > Import Data > select corresponding CSV.
-- For data/raw/expenses.csv, map transaction_date to DATE using YYYY-MM-DD.
-- For data/raw/monthly_budgets.csv, map category and monthly_budget.
