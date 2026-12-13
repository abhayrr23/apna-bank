-- name: 1. Bank overview
SELECT COUNT(*) AS accounts,
       ROUND(SUM(balance) / 100.0, 2) AS total_deposits_held,
       ROUND(AVG(balance) / 100.0, 2) AS avg_balance
FROM accounts;

-- name: 2. Monthly deposits vs withdrawals
SELECT strftime('%Y-%m', created_at) AS month,
       ROUND(SUM(CASE WHEN type = 'DEPOSIT'  THEN amount END) / 100.0, 2) AS deposits,
       ROUND(SUM(CASE WHEN type = 'WITHDRAW' THEN amount END) / 100.0, 2) AS withdrawals,
       COUNT(*) AS transactions
FROM transactions
GROUP BY month
ORDER BY month;

-- name: 3. Top 10 customers by balance
SELECT name, account_no, ROUND(balance / 100.0, 2) AS balance
FROM accounts
ORDER BY balance DESC
LIMIT 10;

-- name: 4. Average transaction size by type
SELECT type, COUNT(*) AS txns, ROUND(AVG(amount) / 100.0, 2) AS avg_amount
FROM transactions
GROUP BY type
ORDER BY avg_amount DESC;

-- name: 5. Customer ranking by total deposited (window function)
SELECT a.name, a.account_no,
       ROUND(SUM(t.amount) / 100.0, 2) AS total_deposited,
       RANK() OVER (ORDER BY SUM(t.amount) DESC) AS deposit_rank
FROM transactions t
JOIN accounts a ON a.account_no = t.account_no
WHERE t.type = 'DEPOSIT'
GROUP BY a.account_no
ORDER BY deposit_rank
LIMIT 10;

-- name: 6. Month-over-month transaction growth (LAG)
WITH monthly AS (
    SELECT strftime('%Y-%m', created_at) AS month, COUNT(*) AS txns
    FROM transactions GROUP BY month
)
SELECT month, txns,
       LAG(txns) OVER (ORDER BY month) AS prev_month,
       ROUND((txns - LAG(txns) OVER (ORDER BY month)) * 100.0
             / LAG(txns) OVER (ORDER BY month), 1) AS growth_pct
FROM monthly
ORDER BY month;

-- name: 7. Dormant accounts (no activity in the last 60 days of data)
WITH last_activity AS (
    SELECT account_no, MAX(created_at) AS last_txn FROM transactions GROUP BY account_no
), data_end AS (SELECT MAX(created_at) AS d FROM transactions)
SELECT a.name, a.account_no, l.last_txn,
       CAST(julianday((SELECT d FROM data_end)) - julianday(l.last_txn) AS INTEGER) AS days_inactive
FROM accounts a
JOIN last_activity l ON l.account_no = a.account_no
WHERE days_inactive > 60
ORDER BY days_inactive DESC;

-- name: 8. Large transactions (over Rs 50,000) flagged for review
SELECT t.created_at, a.name, t.type, ROUND(t.amount / 100.0, 2) AS amount
FROM transactions t
JOIN accounts a ON a.account_no = t.account_no
WHERE t.amount > 5000000 AND t.type IN ('WITHDRAW', 'TRANSFER_OUT')
ORDER BY t.amount DESC
LIMIT 10;

-- name: 9. Busiest hours of the day
SELECT strftime('%H', created_at) AS hour, COUNT(*) AS txns
FROM transactions
GROUP BY hour
ORDER BY txns DESC
LIMIT 5;
