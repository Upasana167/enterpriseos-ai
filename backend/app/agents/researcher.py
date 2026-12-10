from app.orchestration.state import EnterpriseState
from app.tools.sample_data import SAMPLE_PROJECTS
from app.tools.registry import tool_registry


def research_agent(state: EnterpriseState) -> dict:
    task_type = state.get("task_type")

    if task_type == "database_query":
        selected_tool = state.get("selected_tool")
        arguments = state.get("tool_arguments", {})

        if not selected_tool:
            return {
                "evidence": [],
                "tool_results": {},
                "tool_calls": [],
                "errors": state.get("errors", []) + [
                    "No approved database tool was selected."
                ]
            }

        if not isinstance(arguments, dict):
            return {
                "evidence": [],
                "tool_results": {},
                "tool_calls": [{
                    "tool": selected_tool,
                    "status": "failed",
                    "error": "Invalid tool arguments."
                }],
                "errors": state.get("errors", []) + [
                    "Database tool arguments must be a dictionary."
                ]
            }

        tool_call = {
            "tool": selected_tool,
            "arguments": arguments
        }

        try:
            result = tool_registry.execute(
                selected_tool,
                arguments
            )

            tool_call["status"] = "success"

            return {
                "evidence": [],
                "tool_results": {
                    selected_tool: result
                },
                "tool_calls": [tool_call]
            }

        except Exception as exc:
            tool_call["status"] = "failed"
            tool_call["error_type"] = type(exc).__name__

            return {
                "evidence": [],
                "tool_results": {},
                "tool_calls": [tool_call],
                "errors": state.get("errors", []) + [
                    f"Research tool execution failed ({type(exc).__name__})."
                ]
            }

    if task_type != "project_performance":
        return {
            "evidence": [],
            "tool_results": {},
            "tool_calls": [],
            "errors": state.get("errors", []) + [
                f"Research is not configured for task type: {task_type}"
            ]
        }

    # Existing project-performance workflow.
    evidence = [
        {
            "source": "demo_sample_data",
            "project_id": project["project_id"],
            "project_name": project["name"],
            "budget": project["budget"],
            "actual_spend": project["actual_spend"],
            "delay_days": project["delay_days"],
            "resource_utilization": project["resource_utilization"],
            "reported_status": project["status"]
        }
        for project in SAMPLE_PROJECTS
    ]

    return {
        "evidence": evidence,
        "tool_results": {},
        "tool_calls": []
    }
