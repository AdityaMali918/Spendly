from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

from database.db import get_db, init_db, seed_db

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"

with app.app_context():
    init_db()
    seed_db()


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not name or not email or not password:
            return render_template("register.html", error="All fields are required.")

        conn = get_db()
        try:
            existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
            if existing:
                return render_template("register.html", error="Email already registered.")

            password_hash = generate_password_hash(password)
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, password_hash),
            )
            conn.commit()
        finally:
            conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("profile"))
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            return render_template("login.html", error="Email and password are required.")

        conn = get_db()
        try:
            user = conn.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()
        finally:
            conn.close()

        if user is None or not check_password_hash(user["password_hash"], password):
            return render_template("login.html", error="Invalid email or password.")

        session["user_id"] = user["id"]
        return redirect(url_for("profile"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #


@app.route("/profile")
def profile():
    if session.get("user_id") is None:
        return redirect(url_for("login"))

    CATEGORY_ICONS = {
        "food": '<svg class="cat-icon" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M8 2 L8 14 M2 8 L14 8" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/></svg>',
        "transport": '<svg class="cat-icon" viewBox="0 0 16 16" aria-hidden="true"><rect x="2" y="6" width="10" height="5" rx="1" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="4.5" cy="13" r="1.5" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="11.5" cy="13" r="1.5" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>',
        "bills": '<svg class="cat-icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2 L14 2 L14 12 L4 12 Z" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M4 6 L14 6 M4 9 L10 9" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/></svg>',
        "health": '<svg class="cat-icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1 L6 3 L3 6 L3 10 L8 15 L13 10 L13 6 L10 3 L8 1 Z" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></svg>',
        "entertainment": '<svg class="cat-icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 4 L12 8 L4 12 Z" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></svg>',
        "shopping": '<svg class="cat-icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 4 L4 12 L8 14 L12 12 L12 4 Z" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/><path d="M8 4 L8 8" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/></svg>',
        "other": '<svg class="cat-icon" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="3" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M8 5 L8 11 M5 8 L11 8" stroke="currentColor" stroke-width="1" stroke-linecap="round"/></svg>',
    }

    conn = get_db()
    try:
        # Fetch user from DB
        user = conn.execute(
            "SELECT id, name, email, created_at FROM users WHERE id = ?",
            (session["user_id"],),
        ).fetchone()

        # Fetch user's expenses from DB
        expenses = conn.execute(
            "SELECT id, amount, category, date, description FROM expenses WHERE user_id = ? ORDER BY date DESC",
            (session["user_id"],),
        ).fetchall()

        # Compute stats from expenses
        total_spent = sum(e["amount"] for e in expenses)
        transaction_count = len(expenses)

        # Find top category
        category_totals = {}
        for e in expenses:
            cat = e["category"]
            category_totals[cat] = category_totals.get(cat, 0) + e["amount"]
        top_category = max(category_totals, key=category_totals.get) if category_totals else ""

        # Build categories list with totals and percentages
        categories = []
        total = category_totals.get("Food", 0) + category_totals.get("Shopping", 0) + category_totals.get("Bills", 0) + category_totals.get("Transport", 0) + category_totals.get("Other", 0)
        for cat, total_amt in category_totals.items():
            categories.append({
                "name": cat,
                "amount": total_amt,
                "percent": int(total_amt / total * 100) if total > 0 else 0,
                "icon": CATEGORY_ICONS.get(cat.lower(), CATEGORY_ICONS["other"]),
            })

        # Format member_since from created_at
        member_since = user["created_at"] if user and user["created_at"] else ""

    finally:
        conn.close()

    return render_template(
        "profile.html",
        user=user,
        stats={
            "total_spent": total_spent,
            "transaction_count": transaction_count,
            "top_category": top_category,
        },
        transactions=expenses,
        categories=categories,
    )


@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


if __name__ == "__main__":
    app.run(debug=True, port=5001)
