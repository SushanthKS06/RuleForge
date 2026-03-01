from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_healthz():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "environment": "dev"}

def test_create_rule_requires_auth():
    response = client.post(
        "/api/v1/rules/", 
        json={"name": "Test Rule", "environment": "dev"}
    )
    # Because we haven't passed a token
    assert response.status_code == 401

def test_list_rules_requires_auth():
    response = client.get("/api/v1/rules/")
    assert response.status_code == 401
