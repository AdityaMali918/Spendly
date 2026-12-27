import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import database.db as db_mod
import app as app_mod


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = str(tmp_path / "expense_tracker.db")
    monkeypatch.setattr(db_mod, "DB_PATH", db_path)
    db_mod.init_db()
    db_mod.seed_db()
    app_mod.app.config["TESTING"] = True
    with app_mod.app.test_client() as client:
        yield client


def test_register_get_shows_form(client):
    response = client.get("/register")
    assert response.status_code == 200
    html = response.data.decode("utf-8")
    assert 'name="name"' in html
    assert 'name="email"' in html
    assert 'name="password"' in html


def test_register_post_valid_creates_user_and_redirects(client):
    response = client.post(
        "/register",
        data={"name": "Test User", "email": "test@example.com", "password": "secret123"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

    conn = db_mod.get_db()
    try:
        user = conn.execute("SELECT * FROM users WHERE email = ?", ("test@example.com",)).fetchone()
        assert user is not None
        assert user["name"] == "Test User"
        assert user["password_hash"] != "secret123"
        assert user["password_hash"] != ""
    finally:
        conn.close()


def test_register_post_duplicate_email_no_duplicate(client):
    client.post(
        "/register",
        data={"name": "User One", "email": "dup@example.com", "password": "secret123"},
    )
    response = client.post(
        "/register",
        data={"name": "User Two", "email": "dup@example.com", "password": "other456"},
    )
    assert response.status_code == 200
    html = response.data.decode("utf-8")
    assert "already registered" in html.lower()

    conn = db_mod.get_db()
    try:
        count = conn.execute("SELECT COUNT(*) FROM users WHERE email = ?", ("dup@example.com",)).fetchone()[0]
        assert count == 1
    finally:
        conn.close()


def test_register_post_missing_fields_no_row(client):
    response = client.post(
        "/register",
        data={"name": "", "email": "", "password": ""},
    )
    assert response.status_code == 200
    html = response.data.decode("utf-8")
    assert "required" in html.lower()

    conn = db_mod.get_db()
    try:
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        assert count == 1
    finally:
        conn.close()
