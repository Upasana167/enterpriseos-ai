from typing import TypedDict, Any


class EnterpriseState(TypedDict, total=False):
    request: str
    task_type: str
    plan: list[str]
    evidence: list[dict[str, Any]]
    analysis: dict[str, Any]
    validation: dict[str, Any]
    report: str
    errors: list[str]

    # Controlled tool execution and audit trail
    tool_results: dict[str, Any]
    tool_calls: list[dict[str, Any]]

    # LLM-based tool selection
    selected_tool: str
    tool_arguments: dict[str, Any]