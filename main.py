"""Apna Bank - command line application.  Run: python main.py"""
from bank import Bank, BankError, rupees


def login(bank):
    acc = input("Account number: ").strip().upper()
    for attempt in range(3):
        pin = input("PIN: ").strip()
        try:
            if bank.verify_pin(acc, pin):
                return acc
        except BankError as e:
            print(e)
            return None
        print(f"Wrong PIN ({2 - attempt} attempts left).")
    print("Too many wrong attempts.")
    return None


def account_menu(bank, acc):
    while True:
        print(f"\n--- Account {acc} | Balance: {rupees(bank.balance(acc))} ---")
        print("1. Deposit  2. Withdraw  3. Transfer  4. Statement  5. Logout")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                bank.deposit(acc, input("Amount: "))
                print("Deposit successful.")
            elif choice == "2":
                bank.withdraw(acc, input("Amount: "))
                print("Withdrawal successful.")
            elif choice == "3":
                to = input("Receiver account: ").strip().upper()
                bank.transfer(acc, to, input("Amount: "))
                print("Transfer successful.")
            elif choice == "4":
                print(f"{'Date':<20}{'Type':<14}{'Amount':>14}{'Balance':>16}")
                for r in bank.statement(acc):
                    print(f"{r['created_at']:<20}{r['type']:<14}"
                          f"{rupees(r['amount']):>14}{rupees(r['balance_after']):>16}")
            elif choice == "5":
                return
            else:
                print("Invalid choice.")
        except BankError as e:
            print("Error:", e)


def main():
    bank = Bank()
    while True:
        print("\n===== APNA BANK =====")
        print("1. Open account  2. Login  3. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            try:
                acc = bank.create_account(input("Full name: "), input("Set 4-digit PIN: "),
                                          input("Opening deposit (0 for none): ") or "0")
                print(f"Account created. Your account number is {acc}")
            except BankError as e:
                print("Error:", e)
        elif choice == "2":
            acc = login(bank)
            if acc:
                account_menu(bank, acc)
        elif choice == "3":
            print("Thank you for banking with Apna Bank.")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
