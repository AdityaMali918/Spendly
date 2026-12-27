# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Flask-based expense tracker web app, structured as a multi-step student exercise. `app.py` contains the Flask application and routes; most feature routes are placeholders ("coming in Step N") to be implemented. Database layer in `database/db.py` is a stub for Step 1.

## Commands

- Run the app: `python app.py` (starts Flask dev server on port 5001; app at http://localhost:5001)
- Environment: managed with `uv`; Python 3.12 (see `.python-version`). Dependencies in `requirements.txt` (flask, werkzeug, pytest, pytest-flask) — install with `uv pip install -r requirements.txt` or `uv sync`.
- Tests (pytest configured via pytest/pytest-flask): `pytest` to run all, `pytest path/to/test.py::test_name` for a single test. Test file: `tests/test_database_setup.py`.
- Rule: after each development run, run `pytest` and ensure all tests pass before continuing.

## Architecture

- `app.py` — Flask app instance and all route definitions. Templates rendered from `templates/`.
- `database/db.py` — intended to expose `get_db()` (SQLite connection with row_factory + foreign keys), `init_db()`, `seed_db()`. Not yet implemented.
- `src/expense_tracker/` — package stub (`main()` prints hello); wired as console script `expense-tracker` in pyproject.toml but not used by the web app.
- `static/` — CSS/JS assets; `templates/` — Jinja2 templates extending `base.html`.

## Notes

- The dev server runs on port 5001 (not the default 5000).
- `.gitignore` ignores `expense_tracker.db` and `.env`; do not commit secrets.