
import json
from types import SimpleNamespace
from app.orchestration.graph import enterprise_graph

import pytest

from app.agents import supervisor


class MockLLM:
    def __init__(self, content=None, error=None):
        self.content = content
        self.error = error

    def invoke(self, messages):
        if self.error:
            raise self.error

        return SimpleNamespace(content=self.content)


@pytest.mark.parametrize(
    "task_type",
    [
        "project_performance",
        "database_query",
        "general_enterprise_query",
    ],
)
def test_supervisor_classifies_valid_task_types(monkeypatch, task_type):
    mock_llm = MockLLM(
        content=json.dumps({"task_type": task_type})
    )

    monkeypatch.setattr(supervisor, "llm", mock_llm)

    result = supervisor.supervisor_agent({
        "request": "Test enterprise request"
    })

    assert result["task_type"] == task_type


def test_supervisor_falls_back_on_invalid_json(monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "llm",
        MockLLM(content="invalid json")
    )

    result = supervisor.supervisor_agent({
        "request": "Test enterprise request"
    })

    assert result["task_type"] == "general_enterprise_query"


def test_supervisor_falls_back_on_unsupported_task_type(monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "llm",
        MockLLM(
            content=json.dumps({"task_type": "unsupported_task"})
        )
    )

    result = supervisor.supervisor_agent({
        "request": "Test enterprise request"
    })

    assert result["task_type"] == "general_enterprise_query"

def test_supervisor_handles_llm_api_failure(monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "llm",
        MockLLM(error=RuntimeError("API connection failed"))
    )

    result = supervisor.supervisor_agent({
        "request": "Test enterprise request"
    })

    assert result["task_type"] == "general_enterprise_query"

def test_graph_stops_when_supervisor_llm_fails(monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "llm",
        MockLLM(error=RuntimeError("API connection failed"))
    )

    result = enterprise_graph.invoke({
        "request": "Analyze project performance",
        "errors": []
    })

    assert result["task_type"] == "general_enterprise_query"
    assert len(result["errors"]) == 1
    assert "Supervisor LLM execution failed" in result["errors"][0]
    assert "plan" not in result
    assert "report" not in result

