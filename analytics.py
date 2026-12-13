"""
Runs every query in queries.sql, prints the results and saves a chart.
Run:  python seed_demo_data.py   (once)   then   python analytics.py
"""
import re
import sqlite3
import os

DB = "apna_bank.db"
conn = sqlite3.connect(DB)
sql_text = open("queries.sql", encoding="utf-8").read()
blocks = re.split(r"-- name: ", sql_text)[1:]

for block in blocks:
    title, query = block.split("\n", 1)
    cur = conn.execute(query)
    cols = [c[0] for c in cur.description]
    rows = cur.fetchall()
    print(f"\n=== {title} ===")
    print(" | ".join(cols))
    for r in rows[:10]:
        print(" | ".join("" if v is None else str(v) for v in r))

# Chart: monthly deposits vs withdrawals
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    data = conn.execute(blocks[1].split("\n", 1)[1]).fetchall()
    months = [r[0] for r in data]
    dep = [r[1] or 0 for r in data]
    wd = [r[2] or 0 for r in data]
    x = range(len(months))
    plt.figure(figsize=(9, 4.5))
    plt.bar([i - 0.2 for i in x], dep, width=0.4, label="Deposits", color="#2ca02c")
    plt.bar([i + 0.2 for i in x], wd, width=0.4, label="Withdrawals", color="#d62728")
    plt.xticks(list(x), months)
    plt.title("Apna Bank - Monthly Deposits vs Withdrawals (demo data)")
    plt.ylabel("Amount (Rs)")
    plt.legend()
    plt.tight_layout()
    os.makedirs("images", exist_ok=True)
    plt.savefig("images/monthly_flow.png", dpi=150)
    print("\nChart saved to images/monthly_flow.png")
except ImportError:
    print("\n(Install matplotlib to also generate the chart.)")
