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
    app_mod.app.secret_key = "test-secret-key"
    with app_mod.app.test_client() as client:
        yield client


def test_login_get_shows_form(client):
    response = client.get("/login")
    assert response.status_code == 200
    html = response.data.decode("utf-8")
    assert 'name="email"' in html
    assert 'name="password"' in html


def test_login_post_valid_creates_session_and_redirects(client):
    response = client.post(
        "/login",
        data={"email": "demo@spendly.com", "password": "demo123"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert "/profile" in response.headers["Location"]

    with client.session_transaction() as sess:
        assert sess["user_id"] is not None


def test_login_post_invalid_password_shows_error(client):
    response = client.post(
        "/login",
        data={"email": "demo@spendly.com", "password": "wrongpassword"},
    )
    assert response.status_code == 200
    html = response.data.decode("utf-8")
    assert "invalid email or password" in html.lower()

    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_login_post_unknown_email_shows_error(client):
    response = client.post(
        "/login",
        data={"email": "nonexistent@example.com", "password": "demo123"},
    )
    assert response.status_code == 200
    html = response.data.decode("utf-8")
    assert "invalid email or password" in html.lower()

    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_logout_clears_session_and_redirects(client):
    client.post(
        "/login",
        data={"email": "demo@spendly.com", "password": "demo123"},
    )
    with client.session_transaction() as sess:
        assert sess["user_id"] is not None

    response = client.get("/logout", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

    with client.session_transaction() as sess:
        assert "user_id" not in sess
