import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import main
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_dir = tmp_path / "data"
    db_dir.mkdir()
    monkeypatch.setattr(main, "DB_DIR", str(db_dir))
    monkeypatch.setattr(main, "DB_PATH", os.path.join(str(db_dir), "shorturls.db"))
    main.init_db()
    with TestClient(main.app) as c:
        yield c


def test_shorten_and_redirect(client):
    resp = client.post("/shorten", json={"url": "https://example.com/some/page"})
    assert resp.status_code == 201
    data = resp.json()
    assert "short_id" in data
    assert len(data["short_id"]) == 6

    resp = client.get(f"/{data['short_id']}", follow_redirects=False)
    assert resp.status_code == 301
    assert resp.headers["location"].rstrip("/") == "https://example.com/some/page"


def test_stats_endpoint(client):
    resp = client.post("/shorten", json={"url": "https://example.com"})
    short_id = resp.json()["short_id"]

    resp = client.get(f"/{short_id}", follow_redirects=False)
    assert resp.status_code == 301

    resp = client.get(f"/stats/{short_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["short_id"] == short_id
    assert data["clicks"] == 1


def test_redirect_for_missing_link_returns_404(client):
    resp = client.get("/doesnotexist", follow_redirects=False)
    assert resp.status_code == 404
