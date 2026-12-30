# Spec: Profile Data from Database

## Overview

The `/profile` route currently uses hardcoded static data (Priya Mehta, transactions, categories, stats). This step replaces all hardcoded data with real queries against the existing `users` and `expenses` tables in the SQLite database. The profile page should display the authenticated user's actual details, transactions, category breakdown, and stats computed from their expense data.

Depends on Steps 1–4 (database setup, registration, login/logout, profile page design). The `/profile` route is already protected by the session auth from Step 3.

## Depends on

- Step 01 (Database Setup) — `users` and `expenses` tables exist with data.
- Step 02 (Registration) — user accounts can be created.
- Step 03 (Login and Logout) — session-based auth is in place; `/profile` redirects to `/login` when not authenticated.
- Step 04 (Profile Page Design) — `templates/profile.html` is already created and extends `base.html`; UI layout is finalized and ready for data binding.

## Routes

No new routes. Modify the existing `GET /profile` in `app.py` to:

- Redirect unauthenticated users to `/login` (existing guard).
- Fetch the user's row from the `users` table by `session["user_id"]`.
- Query the user's expenses from the `expenses` table (`WHERE user_id = ?`).
- Compute `total_spent`, `transaction_count`, and `top_category` from the fetched expenses.
- Build the `categories` list (per-category totals and percentages) from the expenses data.
- Pass real data to `profile.html` instead of hardcoded Python dicts/lists.

## Database changes

No new tables. Use existing `users` and `expenses` tables.

Queries needed:

1. **Get user**: `SELECT id, name, email, created_at FROM users WHERE id = ?` — with `session["user_id"]` as the parameter.
2. **Get expenses**: `SELECT id, amount, category, date, description FROM expenses WHERE user_id = ORDER BY date DESC`.
3. **Compute stats**:
   - `total_spent` = SUM of all expense amounts for the user.
   - `transaction_count` = COUNT(*) of expenses for the user.
   - `top_category` = category with the highest total amount (compute in Python or with a GROUP BY query).
4. **Category breakdown**: Group expenses by category, compute total amount and percentage per category.

All queries must use **parameterized SQL** (no string formatting). Enable `PRAGMA foreign_keys = ON` on every connection (already the default via `get_db()`).

## Files to change

- `app.py` — modify the `profile()` view function to replace hardcoded data with DB queries.
- `templates/profile.html` — may need minor adjustments if template variables change names; the template already uses `{{ user.name }}`, `{{ user.email }}`, `{{ stats.total_spent }}`, etc. Ensure the template variables match what the new view function passes. The template already extends `base.html` and uses CSS vars; no structural changes needed if variable names are preserved.

## Rules for implementation

- No SQLAlchemy or ORMs — use raw `sqlite3` via `get_db()`.
- Parameterised queries only — never string-format SQL.
- Enable `PRAGMA foreign_keys = ON` on every connection (already set in `get_db()`).
- Use CSS variables — never hardcode hex values in `profile.html`; the existing template already uses CSS vars (`--pct: {{ c.percent }}%`).
- All templates extend `base.html`.
- Authentication guard: check `session.get("user_id")`; if absent, `redirect(url_for("login"))`.
- No inline styles in `profile.html` — use CSS variables only.
- Category icons from the existing `CATEGORY_ICONS` dict can be kept or generated from the category name; keep the existing dict in `app.py` and pass icons to the template as before.
- The `categories` list passed to the template should have: `name`, `amount`, `percent`, `icon` for each category.

## Definition of done

- [ ] Visiting `/profile` without being logged in redirects to `/login`.
- [ ] Visiting `/profile` while logged in returns HTTP 200 and displays the user's actual name and email from the DB.
- [ ] The summary stats (total spent, transaction count, top category) are computed from the user's real expenses data.
- [ ] The transaction history table lists the user's actual expenses from the DB.
- [ ] The category breakdown section shows per-category totals and percentages from the user's expenses.
- [ ] All existing tests pass (`pytest`).
- [ ] No hardcoded user data (names, amounts, categories) remains in the `profile()` view function.
- [ ] All queries use parameterized SQL.
- [ ] The app starts without errors on `python app.py`.