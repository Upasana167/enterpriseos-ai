
import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.api.routes import investigations as investigation_routes


client = TestClient(app)

from datetime import datetime, timezone

class FakeInvestigation:
    def __init__(self, **kwargs):
        self.id = "test-investigation-id"
        self.created_at = datetime.now(timezone.utc)

        for key, value in kwargs.items():
            setattr(self, key, value)


class FakeDatabaseSession:
    def __init__(self):
        self.records = []
        self.committed = False
        self.rolled_back = False
        self.closed = False

    def add(self, record):
        if not hasattr(record, "id") or record.id is None:
            record.id = "test-investigation-id"

        if not hasattr(record, "created_at") or record.created_at is None:
            from datetime import datetime, timezone
            record.created_at = datetime.now(timezone.utc)

        self.records.append(record)

    def commit(self):
        self.committed = True

    def refresh(self, record):
        pass

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True

    def query(self, model):
        return FakeQuery(self.records)



class FakeQuery:
    def __init__(self, records):
        self.records = records

    def count(self):
        return len(self.records)

    def order_by(self, *args):
        return self

    def offset(self, value):
        return self

    def limit(self, value):
        return self

    def all(self):
        return self.records

    def filter(self, *args):
        return self

    def first(self):
        return self.records[0] if self.records else None


@pytest.fixture
def fake_db(monkeypatch):
    db = FakeDatabaseSession()

    monkeypatch.setattr(
        investigation_routes,
        "SessionLocal",
        lambda: db
    )

    return db


def test_create_project_performance_investigation(fake_db, monkeypatch):
    monkeypatch.setattr(
        investigation_routes,
        "run_investigation",
        lambda request: {
            "request": request,
            "task_type": "project_performance",
            "plan": ["Analyze projects"],
            "analysis": {"total_projects": 4},
            "validation": {"passed": True, "errors": []},
            "report": "Project report",
            "errors": []
        }
    )

    response = client.post(
        "/api/v1/investigations",
        json={"request": "Analyze enterprise project performance"}
    )

    assert response.status_code == 200
    assert response.json()["task_type"] == "project_performance"
    assert response.json()["validation"]["passed"] is True
    assert fake_db.committed is True
    assert len(fake_db.records) == 1


def test_create_database_investigation(fake_db, monkeypatch):
    monkeypatch.setattr(
        investigation_routes,
        "run_investigation",
        lambda request: {
            "request": request,
            "task_type": "database_query",
            "plan": ["Check database"],
            "report": "Database connected",
            "errors": []
        }
    )

    response = client.post(
        "/api/v1/investigations",
        json={"request": "Check the database health status"}
    )

    assert response.status_code == 200
    assert response.json()["validation"]["status"] == "not_applicable"
    assert response.json()["validation"]["passed"] is None
    assert response.json()["analysis"] == {}
    assert fake_db.committed is True


def test_create_general_enterprise_investigation(fake_db, monkeypatch):
    monkeypatch.setattr(
        investigation_routes,
        "run_investigation",
        lambda request: {
            "request": request,
            "task_type": "general_enterprise_query",
            "plan": ["Explain enterprise AI"],
            "report": "Enterprise AI response",
            "errors": []
        }
    )

    response = client.post(
        "/api/v1/investigations",
        json={"request": "Explain enterprise AI capabilities"}
    )

    assert response.status_code == 200
    assert response.json()["task_type"] == "general_enterprise_query"
    assert response.json()["validation"]["status"] == "not_applicable"
    assert response.json()["analysis"] == {}
    assert fake_db.committed is True


def test_project_validation_failure_is_rejected(fake_db, monkeypatch):
    monkeypatch.setattr(
        investigation_routes,
        "run_investigation",
        lambda request: {
            "request": request,
            "task_type": "project_performance",
            "plan": [],
            "analysis": {},
            "validation": {"passed": False},
            "report": "Invalid report",
            "errors": []
        }
    )

    response = client.post(
        "/api/v1/investigations",
        json={"request": "Analyze enterprise project performance"}
    )

    assert response.status_code == 422
    assert fake_db.committed is False
    assert fake_db.rolled_back is True


def test_graph_execution_failure_is_rejected(fake_db, monkeypatch):
    monkeypatch.setattr(
        investigation_routes,
        "run_investigation",
        lambda request: {
            "request": request,
            "task_type": "general_enterprise_query",
            "errors": ["Agent execution failed"]
        }
    )

    response = client.post(
        "/api/v1/investigations",
        json={"request": "Explain enterprise AI capabilities"}
    )

    assert response.status_code == 500
    assert fake_db.committed is False
    assert fake_db.rolled_back is True


def test_missing_report_is_rejected(fake_db, monkeypatch):
    monkeypatch.setattr(
        investigation_routes,
        "run_investigation",
        lambda request: {
            "request": request,
            "task_type": "general_enterprise_query",
            "errors": []
        }
    )

    response = client.post(
        "/api/v1/investigations",
        json={"request": "Explain enterprise AI capabilities"}
    )

    assert response.status_code == 500
    assert fake_db.committed is False
    assert fake_db.rolled_back is True
