# Expense Tracker CLI

A Python command-line application for recording income and expenses, storing transactions in SQLite, generating monthly summaries, exporting reports, and creating charts.

## Features

- Add income and expense transactions with date, category, amount, and optional description.
- Store data persistently in SQLite.
- View all transactions or filter by month.
- Calculate monthly income, expenses, and net balance.
- Export transactions to CSV or Excel (`.xlsx`).
- Generate a monthly income/expense and category-spending chart.
- Delete a transaction by ID.
- Validate dates, amounts, and menu selections.

## Requirements

- Python 3.10+
- pip

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/expense-tracker-cli.git
cd expense-tracker-cli

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

## Run

```bash
python main.py
```

The SQLite database is created automatically at `data/expenses.db` on first run.

## Usage

Choose an option from the menu:

1. Add Income
2. Add Expense
3. View Transactions
4. Monthly Summary
5. Export to CSV
6. Export to Excel
7. Generate Monthly Chart
8. Delete Transaction
9. Exit

Dates use `YYYY-MM-DD`. Monthly filters use `YYYY-MM`. If the date is left blank when adding a transaction, today's date is used.

## Output folders

- `data/` — SQLite database
- `exports/` — generated CSV and Excel reports
- `charts/` — generated PNG charts

Generated data and reports are ignored by Git by default.

## Example

For a month with KSh 50,000 income and KSh 18,500 expenses, the monthly summary shows a net balance of KSh 31,500.

## Technologies

Python, SQLite, Pandas, Openpyxl, Matplotlib.
