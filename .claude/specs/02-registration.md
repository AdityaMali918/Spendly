# Spec: Registration

## Overview
This step implements the user registration flow for Spendly. Visitors can create an account by submitting their name, email, and password via the `/register` page. The submitted data is validated, the password is hashed with werkzeug, and a new row is inserted into the `users` table. On success the user is shown success message and then redirected to the login page (or shown a success message); on failure (e.g. duplicate email, missing fields) appropriate feedback is shown. This is Step 2 of the Spendly roadmap, building on the database setup from Step 1.

## Depends on
- Step 01 (Database Setup) — `users` table and `get_db()` helper.

## Routes
- `POST /register` — handle registration form submission, validate input, hash password, insert user — access level: public

## Database changes
No database changes. The `users` table (id, name, email, password_hash, created_at) already exists.

## Templates
- **Modify:** `templates/register.html` — 



## Files to change
- `app.py` — implement `register` route to handle GET (render) and POST (process).
- `templates/register.html` — registration form and error display.

## Files to create
None.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Validate required fields and email uniqueness; show friendly errors.

## Definition of done
- Visiting `/register` shows a form with name, email, password.
- Submitting valid data creates a new user and redirects to `/login`.
- Submitting duplicate email shows an error and does not create a duplicate.
- Missing/invalid fields show validation errors.
- Password is stored hashed, never in plaintext.
- All existing tests pass (`pytest`).
