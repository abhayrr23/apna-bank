"""
Apna Bank - core banking logic (SQLite).
Amounts are stored as integer paise to avoid floating point errors.
"""
import hashlib
import hmac
import os
import sqlite3
from datetime import datetime
from decimal import Decimal, InvalidOperation

DB_PATH = "apna_bank.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    account_no  TEXT UNIQUE NOT NULL,
    name        TEXT NOT NULL,
    pin_hash    TEXT NOT NULL,
    salt        TEXT NOT NULL,
    balance     INTEGER NOT NULL CHECK (balance >= 0),   -- paise
    created_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS transactions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    account_no      TEXT NOT NULL,
    type            TEXT NOT NULL,   -- DEPOSIT, WITHDRAW, TRANSFER_IN, TRANSFER_OUT
    amount          INTEGER NOT NULL CHECK (amount > 0),  -- paise
    balance_after   INTEGER NOT NULL,
    related_account TEXT,
    created_at      TEXT NOT NULL,
    FOREIGN KEY (account_no) REFERENCES accounts (account_no)
);
CREATE INDEX IF NOT EXISTS idx_txn_account ON transactions (account_no);
CREATE INDEX IF NOT EXISTS idx_txn_date ON transactions (created_at);
"""


class BankError(Exception):
    """Raised for any business rule violation (shown to the user)."""


def to_paise(amount):
    try:
        value = Decimal(str(amount))
    except InvalidOperation:
        raise BankError("Invalid amount.")
    if value <= 0 or value != value.quantize(Decimal("0.01")):
        raise BankError("Amount must be positive with at most 2 decimal places.")
    return int(value * 100)


def rupees(paise):
    return f"Rs {paise / 100:,.2f}"


def _hash_pin(pin, salt):
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), bytes.fromhex(salt), 100_000).hex()


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class Bank:
    def __init__(self, db_path=DB_PATH):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)

    # ------------------------------------------------------------ accounts
    def create_account(self, name, pin, opening_deposit="0", ts=None):
        name = name.strip()
        if not name:
            raise BankError("Name cannot be empty.")
        if not (pin.isdigit() and len(pin) == 4):
            raise BankError("PIN must be exactly 4 digits.")
        opening = 0 if str(opening_deposit) in ("0", "0.00") else to_paise(opening_deposit)
        salt = os.urandom(16).hex()
        ts = ts or _now()
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO accounts (account_no, name, pin_hash, salt, balance, created_at) "
                "VALUES ('TMP', ?, ?, ?, 0, ?)", (name, _hash_pin(pin, salt), salt, ts))
            account_no = f"AB{10_000_000 + cur.lastrowid}"
            self.conn.execute("UPDATE accounts SET account_no = ? WHERE id = ?",
                              (account_no, cur.lastrowid))
            if opening:
                self._apply(account_no, "DEPOSIT", opening, None, ts)
        return account_no

    def verify_pin(self, account_no, pin):
        row = self._account(account_no)
        return hmac.compare_digest(row["pin_hash"], _hash_pin(pin, row["salt"]))

    def _account(self, account_no):
        row = self.conn.execute("SELECT * FROM accounts WHERE account_no = ?",
                                (account_no,)).fetchone()
        if row is None:
            raise BankError("Account not found.")
        return row

    def balance(self, account_no):
        return self._account(account_no)["balance"]

    # ---------------------------------------------------------- transactions
    def _apply(self, account_no, kind, paise, related, ts):
        """Change the balance and log the transaction (call inside `with conn`)."""
        row = self._account(account_no)
        delta = paise if kind in ("DEPOSIT", "TRANSFER_IN") else -paise
        new_balance = row["balance"] + delta
        if new_balance < 0:
            raise BankError("Insufficient balance.")
        self.conn.execute("UPDATE accounts SET balance = ? WHERE account_no = ?",
                          (new_balance, account_no))
        self.conn.execute(
            "INSERT INTO transactions (account_no, type, amount, balance_after, related_account, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)", (account_no, kind, paise, new_balance, related, ts))
        return new_balance

    def deposit(self, account_no, amount, ts=None):
        with self.conn:
            return self._apply(account_no, "DEPOSIT", to_paise(amount), None, ts or _now())

    def withdraw(self, account_no, amount, ts=None):
        with self.conn:
            return self._apply(account_no, "WITHDRAW", to_paise(amount), None, ts or _now())

    def transfer(self, from_acc, to_acc, amount, ts=None):
        if from_acc == to_acc:
            raise BankError("Cannot transfer to the same account.")
        self._account(to_acc)               # raises if receiver does not exist
        paise, ts = to_paise(amount), ts or _now()
        with self.conn:                     # both legs succeed or both roll back
            self._apply(from_acc, "TRANSFER_OUT", paise, to_acc, ts)
            self._apply(to_acc, "TRANSFER_IN", paise, from_acc, ts)

    def statement(self, account_no, limit=10):
        return self.conn.execute(
            "SELECT created_at, type, amount, balance_after, related_account "
            "FROM transactions WHERE account_no = ? ORDER BY id DESC LIMIT ?",
            (account_no, limit)).fetchall()
