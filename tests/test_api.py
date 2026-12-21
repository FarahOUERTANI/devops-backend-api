from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_create_and_delete():
    res = client.post("/todos", json={"title": "learn devops"})
    assert res.status_code == 201
    url = f"/todos/{res.json()['id']}"
    assert client.delete(url).status_code == 204
    assert client.delete(url).status_code == 404

def test_empty_title_rejected():
    assert client.post("/todos", json={"title": ""}).status_code == 422