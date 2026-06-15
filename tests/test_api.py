"""
Тесты REST API оркестратора.
Используем TestClient от FastAPI — без реального сервера.
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../orchestrator"))

from fastapi.testclient import TestClient
from api.app import create_app

client = TestClient(create_app())


def test_health_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    assert resp.json()["service"] == "orchestrator"


def test_create_ticket_success():
    resp = client.post("/api/v1/tickets/", json={
        "title": "Не работает принтер",
        "description": "Принтер подключён, но компьютер его не видит уже несколько часов",
        "user_email": "user@example.com"
    })
    assert resp.status_code == 201
    data = resp.json()
    assert "id" in data
    assert data["status"] == "new"
    assert data["title"] == "Не работает принтер"


def test_create_ticket_validation_error():
    """Короткое описание должно вернуть 422."""
    resp = client.post("/api/v1/tickets/", json={
        "title": "Ок",
        "description": "Кратко",
        "user_email": "user@example.com"
    })
    assert resp.status_code == 422


def test_get_ticket_not_found():
    resp = client.get("/api/v1/tickets/nonexistent-id")
    assert resp.status_code == 404


def test_list_tickets():
    resp = client.get("/api/v1/tickets/")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_get_ticket_after_create():
    create = client.post("/api/v1/tickets/", json={
        "title": "Тестовый тикет",
        "description": "Описание тестового тикета для проверки GET запроса",
        "user_email": "test@test.com"
    })
    ticket_id = create.json()["id"]
    get = client.get(f"/api/v1/tickets/{ticket_id}")
    assert get.status_code == 200
    assert get.json()["id"] == ticket_id
