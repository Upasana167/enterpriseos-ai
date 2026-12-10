
import json

from app.core.llm import llm
from app.orchestration.state import EnterpriseState
from app.tools.registry import tool_registry


def tool_selector_agent(state: EnterpriseState) -> dict:
    request = state.get("request", "")
    task_type = state.get("task_type", "")

    if task_type != "database_query":
        return {
            "selected_tool": "",
            "tool_arguments": {}
        }

    tool_definitions = tool_registry.get_tool_definitions()

    messages = [
        (
            "system",
            f"""
            You are the Tool Selection Agent in an enterprise AI platform.

            Select exactly one tool from the approved tool catalogue.

            Approved tools:
            {json.dumps(tool_definitions, indent=2)}

            Rules:
            - Never invent a tool name.
            - Never invent unsupported arguments.
            - Select only the tool needed for the user's request.
            - Use investigations as the table_name for table inspection
              and record reading.
            - Use a limit of 20 unless the user requests another valid limit.
            - Do not generate SQL.
            - Do not execute tools.
            - If no approved tool matches, return an empty tool name.

            Return only valid JSON:

            {{
                "tool_name": "database_health",
                "arguments": {{}}
            }}
            """
        ),
        (
            "human",
            f"""
            User request: {request}

            Investigation plan:
            {state.get("plan", [])}
            """
        )
    ]

    try:
        response = llm.invoke(messages)
        content = response.content.strip()

        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("```", 1)[0]

        result = json.loads(content)

        tool_name = result.get("tool_name")
        arguments = result.get("arguments")

        if not isinstance(tool_name, str):
            raise ValueError("Invalid tool name")

        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a dictionary")

        definitions = {
            tool["name"]: tool
            for tool in tool_definitions
        }

        if tool_name not in definitions:
            raise ValueError("Tool is not registered")

        definition = definitions[tool_name]
        parameters = definition["parameters"]

        allowed_arguments = set(
            parameters["properties"].keys()
        )

        required_arguments = set(
            parameters.get("required", [])
        )

        if set(arguments) - allowed_arguments:
            raise ValueError("Unsupported tool arguments")

        if not required_arguments.issubset(arguments.keys()):
            raise ValueError("Required tool arguments are missing")

        for name, value in arguments.items():
            schema = parameters["properties"][name]

            if schema["type"] == "string":
                if not isinstance(value, str):
                    raise ValueError(f"{name} must be a string")

                if "enum" in schema and value not in schema["enum"]:
                    raise ValueError(f"Invalid value for {name}")

            elif schema["type"] == "integer":
                if not isinstance(value, int) or isinstance(value, bool):
                    raise ValueError(f"{name} must be an integer")

                if value < schema.get("minimum", value):
                    raise ValueError(f"{name} is below the minimum")

                if value > schema.get("maximum", value):
                    raise ValueError(f"{name} exceeds the maximum")

        return {
            "selected_tool": tool_name,
            "tool_arguments": arguments
        }

    except (
        json.JSONDecodeError,
        ValueError,
        AttributeError,
        TypeError
    ) as exc:
        return {
            "selected_tool": "",
            "tool_arguments": {},
            "errors": state.get("errors", []) + [
                f"Tool selection failed: {str(exc)}"
            ]
        }
