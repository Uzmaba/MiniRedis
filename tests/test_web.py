
import pytest

from web import app
from miniredis.runtime import storage


@pytest.fixture
def client():
    storage.flushdb()

    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client

    storage.flushdb()


def test_dashboard_loads(client):
    response = client.get("/")

    assert response.status_code == 200


def test_stats_endpoint(client):
    response = client.get("/api/stats")

    assert response.status_code == 200

    data = response.get_json()

    assert "keys" in data
    assert "commands_processed" in data


def test_add_key(client):
    response = client.post(
        "/api/keys",
        json={"key": "name", "value": "MiniRedis"}
    )

    assert response.status_code == 200
    assert storage.get("name") == "MiniRedis"


def test_get_keys(client):
    storage.set("city", "Mumbai")

    response = client.get("/api/keys")

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["key"] == "city"


def test_search_keys(client):
    storage.set("user_name", "Uzma")
    storage.set("city", "Mumbai")

    response = client.get("/api/keys?search=user")

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["key"] == "user_name"


def test_update_key(client):
    storage.set("name", "Old")

    response = client.put(
        "/api/keys/name",
        json={"value": "New"}
    )

    assert response.status_code == 200
    assert storage.get("name") == "New"


def test_delete_key(client):
    storage.set("temporary", "value")

    response = client.delete("/api/keys/temporary")

    assert response.status_code == 200
    assert storage.exists("temporary") == 0


def test_execute_command(client):
    response = client.post(
        "/api/command",
        json={"command": "SET language Python"}
    )

    assert response.status_code == 200
    assert storage.get("language") == "Python"


def test_command_history(client):
    client.post(
        "/api/command",
        json={"command": "SET framework Flask"}
    )

    response = client.get("/api/history")

    assert response.status_code == 200
    assert len(response.get_json()) >= 1


def test_invalid_key_request(client):
    response = client.post(
        "/api/keys",
        json={"key": "", "value": "value"}
    )

    assert response.status_code == 400


def test_missing_command(client):
    response = client.post(
        "/api/command",
        json={"command": ""}
    )

    assert response.status_code == 400
