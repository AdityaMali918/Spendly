# Plan: Profile Page Design (Step 4) — Static UI

## Design Plan (frontend-design)

Subject: Spendly, personal expense tracker for Indian users (INR). Profile page is the logged-in user's account + activity surface. Audience: returning users landing here post-login. Primary job: confirm identity and give a quick read of spending (totals, recent transactions, category split).

Token system (reuse existing, no new hex): `--ink`, `--paper`, `--paper-card`, `--border`, `--border-soft`, `--accent` (#1a472a), `--accent-2` (#c17f24), `--accent-2-light`, `--danger`, `--font-display` (DM Serif), `--font-body` (DM Sans), `--radius-md/lg`.

Layout: Single centered column (max ~720px) with stacked sections:
1. User info card — avatar monogram (amber ring) + name (display serif) + email + member-since.
2. Summary stats row — 3 stat tiles: total spent, transaction count, top category.
3. Transaction history table — date / description / category badge / amount.
4. Category breakdown — rows with label + amount + progress bar (CSS width via variable-free inline style? Use a CSS class with --pct custom property set inline as a value, acceptable as data-driven width).

Distinctiveness: one surface per section separated by spacing, not nested cards; hairline dividers; category badges as pill chips with per-category CSS classes (no inline color). One orchestrated fade-up on the card. No ALL-CAPS eyebrows, no numbered markers.

## Implementation

### app.py
Replace `/profile` stub with view that:
- guards session (redirect to login)
- passes hardcoded context: `user` dict (name, email, member_since), `stats` dict (total_spent, transaction_count, top_category), `transactions` list of dicts, `categories` list of dicts (name, amount, percent).
- No DB queries.

### templates/profile.html
Extends base.html. Four sections as above. Category badges use classes `badge-food`, `badge-transport`, etc. Progress bar width via `style="--pct: 40%"` (data-driven, not color).

### static/css/style.css
Append profile styles using CSS variables only (no hex). Add badge color classes mapping to existing accent variables where possible; per-category colors can use the existing progress-bar colors already defined (but those are hex — convert to variables? The rule says never hardcode hex in profile.html; CSS can reuse existing hex tokens already in file. To be safe, define category color variables in :root? Existing file has hex in CSS already for hero. We'll reuse existing classes progress-bar-food etc. For badges, create classes using var(--accent) etc. Keep simple: badges use a neutral chip style with category text, color via --ink-soft. Actually spec says category badges must use CSS class not inline colour styles — neutral chip is fine.)

### tests
Update tests/test_profile.py to check new sections: name/email, stats (total spent / transaction count / top category), table rows >=3, category breakdown >=3, redirect when logged out, no hex in template (grep profile.html for #).

Let me implement.<|end|><|start|>Assistant to=Bash<|channel|>analysis <|constrain|>xml<|message|><rfl:parameter name="command">
cat > /tmp/patch.py << 'PYEOF'
import re
p = 'D:/NEW_PROJECTS/expense-tracker/expense-tracker/app.py'
s = open(p).read()
old = '''@app.route("/profile")
def profile():
    user_id = session.get("user_id")
    if user_id is None:
        return redirect(url_for("login"))

    conn = get_db()
    try:
        user = conn.execute(
            "SELECT id, name, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    finally:
        conn.close()

    if user is None:
        session.clear()
        return redirect(url_for("login"))

    return render_template("profile.html", user=user)'''
new = '''@app.route("/profile")
def profile():
    if session.get("user_id") is None:
        return redirect(url_for("login"))

    user = {
        "name": "Priya Mehta",
        "email": "priya.mehta53@gmail.com",
        "member_since": "October 2026",
    }

    stats = {
        "total_spent": 12480.50,
        "transaction_count": 24,
        "top_category": "Food",
    }

    transactions = [
        {"date": "2026-12-25", "description": "Rent", "category": "Bills", "amount": 1344.37},
        {"date": "2026-12-16", "description": "Tea and snacks", "category": "Food", "amount": 407.91},
        {"date": "2026-12-14", "description": "Home decor", "category": "Shopping", "amount": 3786.87},
        {"date": "2026-11-04", "description": "Lunch with colleagues", "category": "Food", "amount": 603.80},
        {"date": "2026-10-30", "description": "Gift", "category": "Other", "amount": 297.70},
    ]

    categories = [
        {"name": "Food", "amount": 2850.00, "percent": 32},
        {"name": "Shopping", "amount": 3786.87, "percent": 28},
        {"name": "Bills", "amount": 2100.00, "percent": 18},
        {"name": "Transport", "amount": 920.00, "percent": 12},
        {"name": "Other", "amount": 823.63, "percent": 10},
    ]

    return render_template(
        "profile.html",
        user=user,
        stats=stats,
        transactions=transactions,
        categories=categories,
    )'''
assert old in s
s = s.replace(old, new)
open(p, 'w').write(s)
print('done')
PYEOF
python /tmp/patch.py