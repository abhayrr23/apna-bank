# apia-bank
A command-line banking system built with Python and SQLite, plus a SQL analytics layer that answers business questions about customers and transactions.

Features

Banking app (main.py)

Open an account with a 4-digit PIN (stored as a salted PBKDF2 hash, never in plain text)
Deposit, withdraw and transfer money between accounts
Mini statement with the last 10 transactions
3 PIN attempts before the login is blocked

Safety rules (bank.py)

Amounts stored as integer paise, so there are no floating point errors
Transfers are atomic: both sides succeed or both roll back
Balance can never go negative (enforced in code and by a database CHECK constraint)
Invalid amounts, unknown accounts and self-transfers are rejected

Analytics (queries.sql, analytics.py) 9 SQL queries using joins, CTEs, CASE, RANK() and LAG() window functions:

#	Business question
1	What is the bank's total balance and average account balance?
2	How do monthly deposits compare with withdrawals?
3	Who are the top 10 customers by balance?
4	What is the average transaction size by type?
5	How do customers rank by total deposited?
6	What is the month-over-month change in transaction volume?
7	Which accounts are dormant (no activity for 60+ days)?
8	Which large withdrawals/transfers should be flagged for review?
9	Which hours of the day are busiest?
Database Design
accounts (id, account_no, name, pin_hash, salt, balance, created_at)
transactions (id, account_no -> accounts, type, amount, balance_after,
              related_account, created_at)
How to Run
bash
pip install -r requirements.txt

python main.py                # use the banking app
python seed_demo_data.py      # create 60 fake customers and ~1,900 transactions
python analytics.py           # run all SQL queries and save the chart

Note: seed_demo_data.py recreates apna_bank.db, so run it only on a fresh setup.

Sample Insights (from the demo data)
Transaction volume peaked in the first month, then settled at roughly 260 to 310 per month.
Deposits are the largest transaction type (average about Rs 17,400) compared with withdrawals (about Rs 10,700).
Afternoon and evening hours (3 PM to 8 PM) are the busiest.
Large withdrawals above Rs 50,000 can be flagged automatically for review.

Monthly flow

All data is randomly generated for demonstration. No real customer information is used.

Limitations
Command-line only, with no web or mobile interface
A single-user local database, not meant for real banking
No account lockout across sessions or two-factor authentication
Future Work
Flask or Streamlit web interface
Power BI / Tableau dashboard on top of the SQL queries
Fraud detection on unusual transaction patterns
