-- Project 9: PL/SQL budget checker
-- Checks one category for a selected month and reports whether it exceeded budget.
CREATE OR REPLACE PROCEDURE check_monthly_budget (
    p_category IN VARCHAR2,
    p_month    IN DATE
) AS
    v_spend  NUMBER(12,2) := 0;
    v_budget NUMBER(12,2) := 0;
BEGIN
    SELECT NVL(SUM(CASE WHEN transaction_type='EXPENSE' THEN amount ELSE -amount END), 0)
      INTO v_spend
      FROM expenses
     WHERE UPPER(category) = UPPER(p_category)
       AND transaction_date >= TRUNC(p_month, 'MM')
       AND transaction_date < ADD_MONTHS(TRUNC(p_month, 'MM'), 1);

    SELECT NVL(MAX(monthly_budget), 0)
      INTO v_budget
      FROM monthly_budgets
     WHERE UPPER(category) = UPPER(p_category);

    DBMS_OUTPUT.PUT_LINE('Category: ' || p_category);
    DBMS_OUTPUT.PUT_LINE('Month: ' || TO_CHAR(p_month, 'YYYY-MM'));
    DBMS_OUTPUT.PUT_LINE('Net spend: ' || TO_CHAR(v_spend, 'FM9999990.00'));
    DBMS_OUTPUT.PUT_LINE('Budget: ' || TO_CHAR(v_budget, 'FM9999990.00'));

    IF v_spend > v_budget THEN
        DBMS_OUTPUT.PUT_LINE('ALERT: OVER BUDGET by ' ||
            TO_CHAR(v_spend-v_budget, 'FM9999990.00'));
    ELSE
        DBMS_OUTPUT.PUT_LINE('Status: WITHIN BUDGET');
    END IF;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        DBMS_OUTPUT.PUT_LINE('No budget or transaction data found for this category.');
END;
/

-- Example:
SET SERVEROUTPUT ON;
BEGIN
    check_monthly_budget('Food', DATE '2025-01-01');
END;
/
