
import json
from types import SimpleNamespace
from app.orchestration.graph import enterprise_graph
from app.agents import supervisor

import pytest

from app.agents import planner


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
def test_planner_generates_valid_plan(monkeypatch, task_type):
    mock_plan = {
        "plan": [
            "Understand the request",
            "Identify relevant information",
            "Validate findings",
            "Prepare the response",
        ]
    }

    monkeypatch.setattr(
        planner,
        "llm",
        MockLLM(content=json.dumps(mock_plan))
    )

    result = planner.planning_agent({
        "request": "Analyze enterprise operations",
        "task_type": task_type,
    })

    assert result["plan"] == mock_plan["plan"]


def test_planner_handles_invalid_json(monkeypatch):
    monkeypatch.setattr(
        planner,
        "llm",
        MockLLM(content="invalid json")
    )

    result = planner.planning_agent({
        "request": "Analyze enterprise operations",
        "task_type": "general_enterprise_query",
    })

    assert result["plan"] == [
        "Understand the enterprise query",
        "Identify the required information",
        "Prepare a response",
    ]


@pytest.mark.parametrize(
    "invalid_plan",
    [
        {"plan": []},
        {"plan": ["Only one step"]},
        {"plan": ["Step 1", "Step 2"]},
        {"plan": ["Step 1", "", "Step 3"]},
        {"plan": ["Step 1", 123, "Step 3"]},
        {"plan": "Not a list"},
        {},
    ],
)
def test_planner_handles_invalid_plan(monkeypatch, invalid_plan):
    monkeypatch.setattr(
        planner,
        "llm",
        MockLLM(content=json.dumps(invalid_plan))
    )

    result = planner.planning_agent({
        "request": "Analyze enterprise operations",
        "task_type": "general_enterprise_query",
    })

    assert len(result["plan"]) == 3
    assert all(isinstance(step, str) and step.strip() for step in result["plan"])


def test_planner_handles_llm_api_failure(monkeypatch):
    monkeypatch.setattr(
        planner,
        "llm",
        MockLLM(error=RuntimeError("API connection failed"))
    )

    result = planner.planning_agent({
        "request": "Analyze enterprise operations",
        "task_type": "general_enterprise_query",
    })

    assert result["plan"] == [
        "Understand the enterprise query",
        "Identify the required information",
        "Prepare a response",
    ]

def test_graph_stops_when_planner_llm_fails(monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "llm",
        MockLLM(
            content=json.dumps({
                "task_type": "general_enterprise_query"
            })
        )
    )

    monkeypatch.setattr(
        planner,
        "llm",
        MockLLM(error=RuntimeError("API connection failed"))
    )

    result = enterprise_graph.invoke({
        "request": "Explain enterprise AI",
        "errors": []
    })

    assert result["task_type"] == "general_enterprise_query"
    assert any(
        "Planner LLM execution failed" in error
        for error in result["errors"]
    )
    assert "report" not in result
