"""
Generate a demo database (fake customers + 6 months of transactions)
so the SQL analysis has data to work on.   Run: python seed_demo_data.py
"""
import os
import random
from datetime import datetime, timedelta
from bank import Bank, BankError

DB = "apna_bank.db"
random.seed(42)
if os.path.exists(DB):
    os.remove(DB)
bank = Bank(DB)

FIRST = ["Aman", "Priya", "Rohit", "Neha", "Karan", "Simran", "Vikram", "Anjali", "Harpreet",
         "Pooja", "Arjun", "Meera", "Gurpreet", "Sneha", "Rahul", "Divya", "Manpreet", "Isha"]
LAST = ["Sharma", "Singh", "Verma", "Gill", "Kaur", "Mehta", "Patel", "Kumar", "Bansal", "Joshi"]

start = datetime(2026, 6, 1)
days = 180
accounts = []
for _ in range(60):
    created = start + timedelta(days=random.randint(0, 30))
    name = f"{random.choice(FIRST)} {random.choice(LAST)}"
    accounts.append(bank.create_account(name, "1234", str(random.randint(5, 80) * 1000),
                                        ts=created.strftime("%Y-%m-%d %H:%M:%S")))

dormant = set(random.sample(accounts, 8))        # these stop transacting early
events = []
for acc in accounts:
    for _ in range(random.randint(8, 45)):
        day = random.randint(0, 40 if acc in dormant else days)
        ts = start + timedelta(days=day, hours=random.randint(9, 20), minutes=random.randint(0, 59))
        events.append((ts, acc))
events.sort()

for ts, acc in events:
    t = ts.strftime("%Y-%m-%d %H:%M:%S")
    kind = random.choices(["deposit", "withdraw", "transfer"], [0.4, 0.35, 0.25])[0]
    amount = round(random.choice([500, 1000, 2000, 5000, 10000, 25000, 60000]) * random.uniform(0.5, 1.5), 2)
    try:
        if kind == "deposit":
            bank.deposit(acc, f"{amount:.2f}", ts=t)
        elif kind == "withdraw":
            bank.withdraw(acc, f"{amount:.2f}", ts=t)
        else:
            bank.transfer(acc, random.choice([a for a in accounts if a != acc]), f"{amount:.2f}", ts=t)
    except BankError:
        pass                                     # insufficient balance, skip

n = bank.conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
print(f"Created {len(accounts)} accounts and {n} transactions in {DB}")
