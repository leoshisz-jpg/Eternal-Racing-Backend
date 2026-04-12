"""Tests for the FastAPI horse endpoints."""

import pytest
from fastapi.testclient import TestClient

from api.horse_router import _horse_registry
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_registry():
    """Clear the in-memory horse registry before each test."""
    _horse_registry.clear()
    yield
    _horse_registry.clear()


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

class TestHealth:
    def test_health(self):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}


# ---------------------------------------------------------------------------
# Horse CRUD
# ---------------------------------------------------------------------------

class TestCreateHorse:
    def test_create_horse(self):
        resp = client.post("/horses", json={"name": "Thunder"})
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Thunder"
        assert "coat_color" in data
        assert "speed" in data
        assert "stamina" in data
        assert "base_color_gene" in data

    def test_create_duplicate_returns_409(self):
        client.post("/horses", json={"name": "Thunder"})
        resp = client.post("/horses", json={"name": "Thunder"})
        assert resp.status_code == 409


class TestListHorses:
    def test_list_empty(self):
        resp = client.get("/horses")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_after_create(self):
        client.post("/horses", json={"name": "A"})
        client.post("/horses", json={"name": "B"})
        resp = client.get("/horses")
        assert resp.status_code == 200
        assert len(resp.json()) == 2


class TestGetHorse:
    def test_get_existing(self):
        client.post("/horses", json={"name": "Star"})
        resp = client.get("/horses/Star")
        assert resp.status_code == 200
        assert resp.json()["name"] == "Star"

    def test_get_not_found(self):
        resp = client.get("/horses/NoSuchHorse")
        assert resp.status_code == 404


class TestDeleteHorse:
    def test_delete_existing(self):
        client.post("/horses", json={"name": "Star"})
        resp = client.delete("/horses/Star")
        assert resp.status_code == 204
        assert client.get("/horses/Star").status_code == 404

    def test_delete_not_found(self):
        resp = client.delete("/horses/NoSuchHorse")
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Breeding
# ---------------------------------------------------------------------------

class TestBreed:
    def test_breed_success(self):
        client.post("/horses", json={"name": "Sire"})
        client.post("/horses", json={"name": "Dam"})
        resp = client.post("/horses/breed", json={
            "sire_name": "Sire",
            "dam_name": "Dam",
            "offspring_name": "Foal",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["sire"]["name"] == "Sire"
        assert data["dam"]["name"] == "Dam"
        assert data["offspring"]["name"] == "Foal"

    def test_breed_missing_sire(self):
        client.post("/horses", json={"name": "Dam"})
        resp = client.post("/horses/breed", json={
            "sire_name": "Ghost",
            "dam_name": "Dam",
            "offspring_name": "Foal",
        })
        assert resp.status_code == 404

    def test_breed_missing_dam(self):
        client.post("/horses", json={"name": "Sire"})
        resp = client.post("/horses/breed", json={
            "sire_name": "Sire",
            "dam_name": "Ghost",
            "offspring_name": "Foal",
        })
        assert resp.status_code == 404

    def test_breed_duplicate_offspring_name(self):
        client.post("/horses", json={"name": "Sire"})
        client.post("/horses", json={"name": "Dam"})
        resp = client.post("/horses/breed", json={
            "sire_name": "Sire",
            "dam_name": "Dam",
            "offspring_name": "Sire",  # already exists
        })
        assert resp.status_code == 409

    def test_offspring_registered(self):
        """After breeding, the offspring should be retrievable via GET."""
        client.post("/horses", json={"name": "Sire"})
        client.post("/horses", json={"name": "Dam"})
        client.post("/horses/breed", json={
            "sire_name": "Sire",
            "dam_name": "Dam",
            "offspring_name": "Foal",
        })
        resp = client.get("/horses/Foal")
        assert resp.status_code == 200
        assert resp.json()["name"] == "Foal"
