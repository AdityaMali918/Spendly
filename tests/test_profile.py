import os
import sys
import re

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


def _login(client):
    return client.post(
        "/login",
        data={"email": "demo@spendly.com", "password": "demo123"},
    )


def test_profile_requires_login(client):
    response = client.get("/profile", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_profile_renders_user_details_when_logged_in(client):
    _login(client)
    response = client.get("/profile")
    assert response.status_code == 200
    html = response.data.decode("utf-8")
    assert "Priya Mehta" in html
    assert "priya.mehta53@gmail.com" in html


def test_profile_shows_summary_stats(client):
    _login(client)
    response = client.get("/profile")
    html = response.data.decode("utf-8")
    assert "Total spent" in html
    assert "Transactions" in html
    assert "Top category" in html


def test_profile_shows_transaction_table(client):
    _login(client)
    response = client.get("/profile")
    html = response.data.decode("utf-8")
    assert "<table" in html
    rows = html.count("<tr>")
    assert rows >= 4  # header + 3 data rows


def test_profile_shows_category_breakdown(client):
    _login(client)
    response = client.get("/profile")
    html = response.data.decode("utf-8")
    assert "Category breakdown" in html
    assert "Food" in html
    assert "Shopping" in html


def test_profile_no_hex_in_template():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates", "profile.html")
    content = open(path).read()
    assert not re.search(r"#[0-9a-fA-F]{3,6}\b", content), "hex color found in profile.html"


def test_profile_does_not_expose_password_hash(client):
    _login(client)
    response = client.get("/profile")
    html = response.data.decode("utf-8")
    assert "password_hash" not in html