from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from substrate.database import get_session
from substrate.main import app


@pytest.fixture(name="client")
def fixture_client():
    engine = create_engine(
        "sqlite:///:memory:",
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def override_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    engine.dispose()


def test_create_root(client: TestClient):
    resp = client.post("/root", json={"content": "hello world"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["content"] == "hello world"
    assert data["node_type"] == "prompt"
    assert data["created_by"] == "human"
    assert data["parent_id"] is None


def test_get_node(client: TestClient):
    resp = client.post("/root", json={"content": "test node"})
    node_id = resp.json()["id"]

    resp = client.get(f"/node/{node_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == node_id


def test_get_node_not_found(client: TestClient):
    resp = client.get("/node/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


def test_toggle_pin(client: TestClient):
    resp = client.post("/root", json={"content": "pin me"})
    node_id = resp.json()["id"]
    assert resp.json()["pinned"] is False

    resp = client.post(f"/node/{node_id}/pin")
    assert resp.status_code == 200
    assert resp.json()["pinned"] is True

    resp = client.post(f"/node/{node_id}/pin")
    assert resp.json()["pinned"] is False


def test_reason_endpoint(client: TestClient):
    root_resp = client.post("/root", json={"content": "start reasoning"})
    node_id = root_resp.json()["id"]

    with patch("substrate.engine.call_model", return_value="reasoned output"):
        resp = client.post(
            f"/reason/{node_id}",
            json={"content": "what should we do?"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["content"] == "reasoned output"
    assert data["parent_id"] == node_id
    assert data["created_by"] == "agent"


def test_reason_not_found(client: TestClient):
    with patch("substrate.engine.call_model", return_value="x"):
        resp = client.post(
            "/reason/00000000-0000-0000-0000-000000000000",
            json={"content": "test"},
        )
    assert resp.status_code == 404


def test_graph_endpoint(client: TestClient):
    root_resp = client.post("/root", json={"content": "root"})
    node_id = root_resp.json()["id"]

    with patch("substrate.engine.call_model", return_value="child"):
        client.post(f"/reason/{node_id}", json={"content": "branch"})

    resp = client.get("/graph")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["nodes"]) == 2
    assert len(data["edges"]) == 1


def test_path_endpoint(client: TestClient):
    root_resp = client.post("/root", json={"content": "root"})
    root_id = root_resp.json()["id"]

    with patch("substrate.engine.call_model", return_value="child"):
        child_resp = client.post(
            f"/reason/{root_id}", json={"content": "next"}
        )
    child_id = child_resp.json()["id"]

    resp = client.get(f"/path/{child_id}")
    assert resp.status_code == 200
    path = resp.json()
    assert len(path) == 2
    assert path[0]["node"]["id"] == root_id
    assert path[0]["depth"] == 1
    assert path[1]["node"]["id"] == child_id
    assert path[1]["depth"] == 0


def test_graph_empty(client: TestClient):
    resp = client.get("/graph")
    assert resp.status_code == 200
    assert resp.json() == {"nodes": [], "edges": []}
