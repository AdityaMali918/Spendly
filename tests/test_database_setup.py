import os
import sqlite3
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import database.db as db_mod


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "expense_tracker.db")


@pytest.fixture
def connection(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    yield conn
    conn.close()


def test_get_db_returns_connection_with_row_factory_and_foreign_keys(db_path):
    original_db_path = db_mod.DB_PATH
    db_mod.DB_PATH = db_path
    try:
        conn = db_mod.get_db()
        assert conn.row_factory is sqlite3.Row
        cur = conn.execute("PRAGMA foreign_keys")
        assert cur.fetchone()[0] == 1
        conn.close()
    finally:
        db_mod.DB_PATH = original_db_path


def test_init_db_creates_users_table(db_path):
    original_db_path = db_mod.DB_PATH
    db_mod.DB_PATH = db_path
    try:
        db_mod.init_db()

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()
            table_names = [r["name"] for r in tables]
            assert "users" in table_names
            assert "expenses" in table_names
        finally:
            conn.close()
    finally:
        db_mod.DB_PATH = original_db_path


def test_init_db_is_idempotent(db_path):
    original_db_path = db_mod.DB_PATH
    db_mod.DB_PATH = db_path
    try:
        db_mod.init_db()
        db_mod.init_db()

        conn = sqlite3.connect(db_path)
        try:
            count = conn.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name IN ('users','expenses')"
            ).fetchone()[0]
            assert count == 2
        finally:
            conn.close()
    finally:
        db_mod.DB_PATH = original_db_path


def test_users_table_schema(db_path):
    original_db_path = db_mod.DB_PATH
    db_mod.DB_PATH = db_path
    try:
        db_mod.init_db()

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
            columns = conn.execute("PRAGMA table_info(users)").fetchall()
            col_map = {c["name"]: c for c in columns}

            assert "id" in col_map
            assert col_map["id"]["pk"] == 1
            assert col_map["name"]["notnull"] == 1
            assert col_map["email"]["notnull"] == 1
            assert col_map["password_hash"]["notnull"] == 1
            assert col_map["created_at"]["dflt_value"] == "datetime('now')"
        finally:
            conn.close()
    finally:
        db_mod.DB_PATH = original_db_path


def test_expenses_table_schema(db_path):
    original_db_path = db_mod.DB_PATH
    db_mod.DB_PATH = db_path
    try:
        db_mod.init_db()

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
            columns = conn.execute("PRAGMA table_info(expenses)").fetchall()
            col_map = {c["name"]: c for c in columns}

            assert col_map["user_id"]["notnull"] == 1
            assert col_map["amount"]["notnull"] == 1
            assert col_map["category"]["notnull"] == 1
            assert col_map["date"]["notnull"] == 1
            assert col_map["description"]["notnull"] == 0
        finally:
            conn.close()
    finally:
        db_mod.DB_PATH = original_db_path


def test_seed_db_inserts_demo_user_and_expenses(db_path):
    original_db_path = db_mod.DB_PATH
    db_mod.DB_PATH = db_path
    try:
        db_mod.init_db()
        db_mod.seed_db()

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
            users = conn.execute("SELECT * FROM users").fetchall()
            assert len(users) == 1
            assert users[0]["name"] == "Demo User"
            assert users[0]["email"] == "demo@spendly.com"
            assert users[0]["password_hash"] != ""

            expenses = conn.execute("SELECT * FROM expenses").fetchall()
            assert len(expenses) == 8
            for e in expenses:
                assert e["user_id"] == users[0]["id"]

            categories = {e["category"] for e in expenses}
            expected = {
                "Food",
                "Transport",
                "Bills",
                "Health",
                "Entertainment",
                "Shopping",
                "Other",
            }
            assert categories == expected
        finally:
            conn.close()
    finally:
        db_mod.DB_PATH = original_db_path


def test_seed_db_prevents_duplicates(db_path):
    original_db_path = db_mod.DB_PATH
    db_mod.DB_PATH = db_path
    try:
        db_mod.init_db()
        db_mod.seed_db()
        db_mod.seed_db()
        db_mod.seed_db()

        conn = sqlite3.connect(db_path)
        try:
            users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            assert users == 1

            expenses = conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
            assert expenses == 8
        finally:
            conn.close()
    finally:
        db_mod.DB_PATH = original_db_path


def test_foreign_key_enforcement(db_path):
    original_db_path = db_mod.DB_PATH
    db_mod.DB_PATH = db_path
    try:
        db_mod.init_db()

        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            with pytest.raises(sqlite3.IntegrityError):
                conn.execute(
                    "INSERT INTO expenses (user_id, amount, category, date) VALUES (999, 10.0, 'Food', '2026-12-01')"
                )
                conn.commit()
        finally:
            conn.close()
    finally:
        db_mod.DB_PATH = original_db_path


def test_unique_email_constraint(db_path):
    original_db_path = db_mod.DB_PATH
    db_mod.DB_PATH = db_path
    try:
        db_mod.init_db()

        conn = sqlite3.connect(db_path)
        try:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES ('User 1', 'a@b.com', 'hash1')"
            )
            with pytest.raises(sqlite3.IntegrityError):
                conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES ('User 2', 'a@b.com', 'hash2')"
                )
                conn.commit()
        finally:
            conn.close()
    finally:
        db_mod.DB_PATH = original_db_path