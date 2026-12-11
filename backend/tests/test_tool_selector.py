
import pytest

from app.agents import tool_selector


class MockLLM:
    def __init__(self, content=None, error=None):
        self.content = content
        self.error = error

    def invoke(self, messages):
        if self.error:
            raise self.error

        class Response:
            def __init__(self, content):
                self.content = content

        return Response(self.content)


def test_valid_database_health_selection(monkeypatch):
    monkeypatch.setattr(
        tool_selector,
        "llm",
        MockLLM('{"tool_name": "database_health", "arguments": {}}')
    )

    result = tool_selector.tool_selector_agent({
        "request": "Check database health",
        "task_type": "database_query",
        "plan": []
    })

    assert result["selected_tool"] == "database_health"
    assert result["tool_arguments"] == {}
    assert "errors" not in result


def test_valid_table_inspection_selection(monkeypatch):
    monkeypatch.setattr(
        tool_selector,
        "llm",
        MockLLM(
            '{"tool_name": "inspect_database_table", '
            '"arguments": {"table_name": "investigations"}}'
        )
    )

    result = tool_selector.tool_selector_agent({
        "request": "Inspect the investigations table",
        "task_type": "database_query",
        "plan": []
    })

    assert result["selected_tool"] == "inspect_database_table"
    assert result["tool_arguments"] == {
        "table_name": "investigations"
    }


def test_valid_record_read_selection(monkeypatch):
    monkeypatch.setattr(
        tool_selector,
        "llm",
        MockLLM(
            '{"tool_name": "read_database_records", '
            '"arguments": {"table_name": "investigations", "limit": 20}}'
        )
    )

    result = tool_selector.tool_selector_agent({
        "request": "Read investigation records",
        "task_type": "database_query",
        "plan": []
    })

    assert result["selected_tool"] == "read_database_records"
    assert result["tool_arguments"]["table_name"] == "investigations"
    assert result["tool_arguments"]["limit"] == 20


@pytest.mark.parametrize(
    "content",
    [
        "not valid json",
        '{"tool_name": "unknown_tool", "arguments": {}}',
        '{"tool_name": "database_health", "arguments": {"sql": "SELECT 1"}}',
        '{"tool_name": "inspect_database_table", "arguments": {}}',
        '{"tool_name": "inspect_database_table", "arguments": {"table_name": "users"}}',
        '{"tool_name": "read_database_records", "arguments": {"table_name": "investigations", "limit": 101}}',
        '{"tool_name": "read_database_records", "arguments": {"table_name": "investigations", "limit": "20"}}',
        '{"tool_name": "database_health", "arguments": []}',
    ]
)
def test_invalid_tool_selection(monkeypatch, content):
    monkeypatch.setattr(
        tool_selector,
        "llm",
        MockLLM(content)
    )

    result = tool_selector.tool_selector_agent({
        "request": "Check database",
        "task_type": "database_query",
        "plan": []
    })

    assert result["selected_tool"] == ""
    assert result["tool_arguments"] == {}
    assert len(result["errors"]) == 1


def test_llm_api_failure(monkeypatch):
    monkeypatch.setattr(
        tool_selector,
        "llm",
        MockLLM(error=RuntimeError("API unavailable"))
    )

    result = tool_selector.tool_selector_agent({
        "request": "Check database health",
        "task_type": "database_query",
        "plan": [],
        "errors": []
    })

    assert result["selected_tool"] == ""
    assert result["tool_arguments"] == {}
    assert "Tool selection failed (RuntimeError)." in result["errors"]


def test_existing_errors_are_preserved(monkeypatch):
    monkeypatch.setattr(
        tool_selector,
        "llm",
        MockLLM(error=RuntimeError("API unavailable"))
    )

    result = tool_selector.tool_selector_agent({
        "request": "Check database health",
        "task_type": "database_query",
        "plan": [],
        "errors": ["Previous agent failed"]
    })

    assert result["errors"][0] == "Previous agent failed"
    assert result["errors"][1] == "Tool selection failed (RuntimeError)."


def test_non_database_query_skips_llm(monkeypatch):
    class UnexpectedLLM:
        def invoke(self, messages):
            raise AssertionError("LLM should not be called")

    monkeypatch.setattr(
        tool_selector,
        "llm",
        UnexpectedLLM()
    )

    result = tool_selector.tool_selector_agent({
        "request": "Explain project performance",
        "task_type": "project_performance",
        "plan": []
    })

    assert result["selected_tool"] == ""
    assert result["tool_arguments"] == {}
