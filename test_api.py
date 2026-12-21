import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fastapi.testclient import TestClient
from customer_ticket_api.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_get_all_tickets():
    response = client.get("/tickets")
    assert response.status_code == 200


def test_create_ticket():
    ticket_data = {
        "customer_name": "Test User",
        "customer_email": "test@gmail.com",
        "subject": "Test Ticket",
        "description": "This is a test ticket",
        "priority": "Medium"
    }

    response = client.post("/tickets", json=ticket_data)
    assert response.status_code == 200
    assert response.json()["message"] == "Ticket created successfully"


def test_get_ticket_not_found():
    response = client.get("/tickets/99999")
    assert response.status_code == 404