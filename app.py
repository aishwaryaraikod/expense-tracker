from flask import Flask, render_template, request, redirect, url_for, flash
import csv
import os
from datetime import date
from collections import defaultdict

app = Flask(__name__)
app.secret_key = "expense-tracker-secret-key"

DATA_FILE = os.path.join(os.path.dirname(__file__), "expenses.csv")
FIELDS = ["id", "date", "category", "description", "amount"]

CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Education", "Health", "Other"]


def ensure_csv():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()


def read_expenses():
    ensure_csv()
    with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save_expense(expense):
    ensure_csv()
    expenses = read_expenses()
    next_id = max((int(item["id"]) for item in expenses), default=0) + 1
    expense["id"] = str(next_id)
    with open(DATA_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writerow(expense)


@app.route("/", methods=["GET"])
def index():
    expenses = read_expenses()
    selected_category = request.args.get("category", "All")
    selected_month = request.args.get("month", "")

    filtered = expenses
    if selected_category != "All":
        filtered = [e for e in filtered if e["category"] == selected_category]
    if selected_month:
        filtered = [e for e in filtered if e["date"].startswith(selected_month)]

    filtered = sorted(filtered, key=lambda e: (e["date"], int(e["id"])), reverse=True)

    totals = defaultdict(float)
    for expense in expenses:
        try:
            totals[expense["category"]] += float(expense["amount"])
        except (ValueError, TypeError):
            continue

    total_spent = sum(totals.values())
    return render_template(
        "index.html",
        expenses=filtered,
        categories=CATEGORIES,
        selected_category=selected_category,
        selected_month=selected_month,
        totals=dict(totals),
        total_spent=total_spent,
        today=date.today().isoformat()
    )


@app.route("/add", methods=["POST"])
def add_expense():
    expense_date = request.form.get("date", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    amount_text = request.form.get("amount", "").strip()

    try:
        amount = float(amount_text)
        if amount <= 0:
            raise ValueError
    except ValueError:
        flash("Please enter an amount greater than zero.", "error")
        return redirect(url_for("index"))

    if not expense_date or category not in CATEGORIES or not description:
        flash("Please complete all fields with valid values.", "error")
        return redirect(url_for("index"))

    save_expense({
        "date": expense_date,
        "category": category,
        "description": description,
        "amount": f"{amount:.2f}"
    })
    flash("Expense added successfully!", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    ensure_csv()
    app.run(debug=True)
