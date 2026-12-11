
import pytest

from app.agents import researcher


def test_database_tool_executes_successfully(monkeypatch):
    expected_result = {"connected": True}

    def mock_execute(tool_name, arguments):
        assert tool_name == "database_health"
        assert arguments == {}
        return expected_result

    monkeypatch.setattr(
        researcher.tool_registry,
        "execute",
        mock_execute
    )

    result = researcher.research_agent({
        "task_type": "database_query",
        "selected_tool": "database_health",
        "tool_arguments": {},
        "errors": []
    })

    assert result["tool_results"] == {
        "database_health": expected_result
    }
    assert result["tool_calls"][0]["status"] == "success"
    assert result["evidence"] == []
    assert "errors" not in result


def test_missing_tool_selection():
    result = researcher.research_agent({
        "task_type": "database_query",
        "selected_tool": "",
        "tool_arguments": {},
        "errors": []
    })

    assert result["evidence"] == []
    assert result["tool_results"] == {}
    assert result["tool_calls"] == []
    assert "No approved database tool was selected." in result["errors"]


def test_invalid_tool_arguments():
    result = researcher.research_agent({
        "task_type": "database_query",
        "selected_tool": "database_health",
        "tool_arguments": ["invalid"],
        "errors": []
    })

    assert result["evidence"] == []
    assert result["tool_results"] == {}
    assert result["tool_calls"][0]["status"] == "failed"
    assert result["tool_calls"][0]["error"] == "Invalid tool arguments."
    assert "Database tool arguments must be a dictionary." in result["errors"]


def test_database_tool_execution_failure(monkeypatch):
    def mock_execute(tool_name, arguments):
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(
        researcher.tool_registry,
        "execute",
        mock_execute
    )

    result = researcher.research_agent({
        "task_type": "database_query",
        "selected_tool": "database_health",
        "tool_arguments": {},
        "errors": []
    })

    assert result["tool_results"] == {}
    assert result["tool_calls"][0]["status"] == "failed"
    assert result["tool_calls"][0]["error_type"] == "RuntimeError"
    assert "Research tool execution failed (RuntimeError)." in result["errors"]


def test_existing_errors_are_preserved(monkeypatch):
    def mock_execute(tool_name, arguments):
        raise ValueError("Invalid operation")

    monkeypatch.setattr(
        researcher.tool_registry,
        "execute",
        mock_execute
    )

    result = researcher.research_agent({
        "task_type": "database_query",
        "selected_tool": "database_health",
        "tool_arguments": {},
        "errors": ["Previous agent failed"]
    })

    assert result["errors"][0] == "Previous agent failed"
    assert result["errors"][1] == "Research tool execution failed (ValueError)."


def test_project_performance_returns_sample_evidence():
    result = researcher.research_agent({
        "task_type": "project_performance",
        "errors": []
    })

    assert len(result["evidence"]) == 4
    assert result["evidence"][0]["source"] == "demo_sample_data"
    assert result["evidence"][0]["project_id"] == "PRJ-001"
    assert result["tool_results"] == {}
    assert result["tool_calls"] == []
    assert "errors" not in result


def test_project_evidence_contains_required_fields():
    result = researcher.research_agent({
        "task_type": "project_performance",
        "errors": []
    })

    required_fields = {
        "source",
        "project_id",
        "project_name",
        "budget",
        "actual_spend",
        "delay_days",
        "resource_utilization",
        "reported_status"
    }

    for evidence in result["evidence"]:
        assert required_fields.issubset(evidence.keys())
        assert evidence["source"] == "demo_sample_data"


def test_unsupported_task_type():
    result = researcher.research_agent({
        "task_type": "unsupported_task",
        "errors": []
    })

    assert result["evidence"] == []
    assert result["tool_results"] == {}
    assert result["tool_calls"] == []
    assert "Research is not configured for task type: unsupported_task" in result["errors"]


def test_existing_errors_preserved_for_unsupported_task():
    result = researcher.research_agent({
        "task_type": "unsupported_task",
        "errors": ["Previous failure"]
    })

    assert result["errors"][0] == "Previous failure"
    assert result["errors"][1] == (
        "Research is not configured for task type: unsupported_task"
    )
