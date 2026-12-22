"""Interactive command-line Expense Tracker."""
import csv
from datetime import date, datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import database

ROOT = Path(__file__).parent
EXPORT_DIR = ROOT / "exports"
CHART_DIR = ROOT / "charts"
CURRENCY = "KSh"


def money(value):
    return f"{CURRENCY} {value:,.2f}"


def prompt_date():
    while True:
        value = input("Date (YYYY-MM-DD, blank for today): ").strip()
        if not value:
            return date.today().isoformat()
        try:
            return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Invalid date. Please use YYYY-MM-DD (example: 2026-12-22).")


def prompt_amount():
    while True:
        try:
            amount = float(input("Amount (KSh): ").strip())
            if amount <= 0:
                raise ValueError
            return round(amount, 2)
        except ValueError:
            print("Enter a valid amount greater than zero.")


def add_transaction(transaction_type):
    print(f"\n--- Add {transaction_type.title()} ---")
    transaction_date = prompt_date()
    category = input("Category: ").strip()
    while not category:
        print("Category cannot be empty.")
        category = input("Category: ").strip()
    amount = prompt_amount()
    description = input("Description (optional): ").strip()
    transaction_id = database.add_transaction(
        transaction_type, transaction_date, category, amount, description
    )
    print(f"Saved successfully. Transaction ID: {transaction_id}")


def display_transactions(rows):
    if not rows:
        print("No transactions found.")
        return
    print("\n" + "-" * 92)
    print(f"{'ID':<5} {'DATE':<12} {'TYPE':<10} {'CATEGORY':<18} {'AMOUNT':>16}  DESCRIPTION")
    print("-" * 92)
    for row in rows:
        print(f"{row['id']:<5} {row['date']:<12} {row['transaction_type']:<10} "
              f"{row['category'][:17]:<18} {money(row['amount']):>16}  {row['description']}")
    print("-" * 92)


def view_transactions():
    month = input("Filter by month YYYY-MM (blank for all): ").strip()
    if month:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            print("Invalid month. Use YYYY-MM.")
            return
    display_transactions(database.get_transactions(month or None))


def monthly_summary():
    month = input("Month YYYY-MM (blank for current month): ").strip()
    if not month:
        month = date.today().strftime("%Y-%m")
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Use YYYY-MM.")
        return

    totals = database.get_monthly_totals(month)
    balance = totals["income"] - totals["expense"]
    print("\n" + "=" * 44)
    print(f"           SUMMARY: {month}")
    print("=" * 44)
    print(f"Total income:       {money(totals['income'])}")
    print(f"Total expenses:     {money(totals['expense'])}")
    print("-" * 44)
    print(f"Net balance:        {money(balance)}")
    print("=" * 44)


def export_transactions(file_type):
    rows = database.get_transactions()
    if not rows:
        print("There are no transactions to export.")
        return
    EXPORT_DIR.mkdir(exist_ok=True)
    data = [dict(row) for row in rows]
    df = pd.DataFrame(data)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if file_type == "csv":
        path = EXPORT_DIR / f"transactions_{timestamp}.csv"
        df.to_csv(path, index=False, encoding="utf-8")
    else:
        path = EXPORT_DIR / f"transactions_{timestamp}.xlsx"
        df.to_excel(path, index=False, engine="openpyxl")
    print(f"Export complete: {path.relative_to(ROOT)}")


def generate_chart():
    month = input("Month YYYY-MM (blank for current month): ").strip()
    if not month:
        month = date.today().strftime("%Y-%m")
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Use YYYY-MM.")
        return

    rows = database.get_transactions(month)
    if not rows:
        print("No transactions found for that month.")
        return

    totals = {"income": 0.0, "expense": 0.0}
    category_expenses = {}
    for row in rows:
        if row["transaction_type"] == "income":
            totals["income"] += row["amount"]
        else:
            totals["expense"] += row["amount"]
            category_expenses[row["category"]] = category_expenses.get(row["category"], 0) + row["amount"]

    CHART_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    axes[0].bar(["Income", "Expenses"], [totals["income"], totals["expense"]])
    axes[0].set_title(f"Income vs Expenses — {month}")
    axes[0].set_ylabel("Amount (KSh)")
    axes[0].grid(axis="y", alpha=0.25)

    if category_expenses:
        axes[1].pie(category_expenses.values(), labels=category_expenses.keys(),
                    autopct="%1.1f%%", startangle=90)
        axes[1].set_title("Expenses by Category")
    else:
        axes[1].text(0.5, 0.5, "No expenses recorded", ha="center", va="center")
        axes[1].set_title("Expenses by Category")

    fig.tight_layout()
    path = CHART_DIR / f"monthly_summary_{month}.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    print(f"Chart saved: {path.relative_to(ROOT)}")


def delete_transaction():
    value = input("Enter transaction ID to delete: ").strip()
    try:
        transaction_id = int(value)
        if transaction_id <= 0:
            raise ValueError
    except ValueError:
        print("Please enter a valid positive transaction ID.")
        return
    if database.delete_transaction(transaction_id):
        print("Transaction deleted.")
    else:
        print("No transaction found with that ID.")


def show_menu():
    print("\n" + "=" * 42)
    print("           EXPENSE TRACKER CLI")
    print("=" * 42)
    print("1. Add Income")
    print("2. Add Expense")
    print("3. View Transactions")
    print("4. Monthly Summary")
    print("5. Export to CSV")
    print("6. Export to Excel")
    print("7. Generate Monthly Chart")
    print("8. Delete Transaction")
    print("9. Exit")
    print("=" * 42)


def main():
    database.initialize_database()
    print("Welcome to Expense Tracker CLI!")
    actions = {
        "1": lambda: add_transaction("income"),
        "2": lambda: add_transaction("expense"),
        "3": view_transactions,
        "4": monthly_summary,
        "5": lambda: export_transactions("csv"),
        "6": lambda: export_transactions("excel"),
        "7": generate_chart,
        "8": delete_transaction,
    }
    while True:
        show_menu()
        choice = input("Choose an option (1-9): ").strip()
        if choice == "9":
            print("Thank you for using Expense Tracker CLI. Goodbye!")
            break
        action = actions.get(choice)
        if action:
            try:
                action()
            except Exception as exc:
                print(f"An error occurred: {exc}")
        else:
            print("Invalid choice. Please select 1-9.")


if __name__ == "__main__":
    main()
