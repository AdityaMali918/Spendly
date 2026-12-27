# Spec: Login and Logout

## Overview
This step implements user login and logout for Spendly. Registered users can authenticate via email/password on `/login`; valid credentials create a server-side session and redirect to `/profile`. Invalid credentials show an error without revealing whether the email exists. `/logout` clears the session and redirects to `/login`. This is Step 3 of the Spendly roadmap, building on database setup (Step 1) and registration (Step 2).

## Depends on
- Step 01 (Database Setup) — `users` table and `get_db()` helper.
- Step 02 (Registration) — users can register so accounts exist to log in to.

## Routes
- `GET /login` — render login form — access level: public (already exists, renders login.html)
- `POST /login` — validate email/password, create session, redirect `/profile` — access level: public
- `GET /logout` — clear session, redirect `/login` — access level: logged-in

## Database changes
No database changes. The `users` table (id, name, email, password_hash, created_at) already exists.

## Templates
- **Modify:** `templates/login.html` — add form with email, password fields and POST to `/login`; display validation errors; ensure it extends `base.html`.
- **Create:** none.

## Files to change
- `app.py` — implement `POST /login` (verify password with `check_password_hash`, set session), implement `GET /logout` (clear session, redirect), set `app.secret_key`, import `session`, `check_password_hash`.
- `templates/login.html` — login form and error display.

## Files to create
- `tests/test_login_logout.py` — login/logout behavior tests.

## New dependencies
No new dependencies. `flask.session` and `werkzeug.security.check_password_hash` are already available.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords verified with `werkzeug.security.check_password_hash`, never compared plaintext
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Session-based auth; set `app.secret_key`
- Generic error messages (do not reveal whether email exists)

## Definition of done
- Visiting `/login` shows a form with email and password fields.
- POST valid credentials creates a session and redirects to `/profile`.
- POST invalid credentials shows an error and does not create a session.
- GET `/logout` clears the session and redirects to `/login`.
- Passwords never stored or compared in plaintext.
- All existing tests pass (`pytest`).
