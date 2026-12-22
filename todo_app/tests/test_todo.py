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
    monkeypatch.setattr(main, "DB_PATH", os.path.join(str(db_dir), "todos.db"))
    main.init_db()
    with TestClient(main.app) as c:
        yield c


def test_create_and_list_item(client):
    resp = client.post("/items", json={"title": "Купить молоко", "description": "2 литра"})
    assert resp.status_code == 201
    item = resp.json()
    assert item["id"] == 1
    assert item["title"] == "Купить молоко"
    assert item["completed"] is False

    resp = client.get("/items")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_get_update_delete_item(client):
    resp = client.post("/items", json={"title": "Задача 1"})
    item_id = resp.json()["id"]

    resp = client.get(f"/items/{item_id}")
    assert resp.status_code == 200

    resp = client.put(f"/items/{item_id}", json={"completed": True})
    assert resp.status_code == 200
    assert resp.json()["completed"] is True

    resp = client.delete(f"/items/{item_id}")
    assert resp.status_code == 204

    resp = client.get(f"/items/{item_id}")
    assert resp.status_code == 404


def test_missing_item_returns_404(client):
    resp = client.get("/items/999")
    assert resp.status_code == 404
