import json

from app.core.llm import llm
from app.orchestration.state import EnterpriseState


def planning_agent(state: EnterpriseState) -> dict:
    task_type = state.get("task_type", "general_enterprise_query")
    request = state.get("request", "")

    fallback_plan = [
        "Understand the enterprise query",
        "Identify the required information",
        "Prepare a response"
    ]

    if task_type == "project_performance":
        fallback_plan = [
            "Retrieve enterprise project records",
            "Investigate budget overruns and project delays",
            "Analyse resource utilization",
            "Identify and prioritize project risks",
            "Validate findings and calculations",
            "Generate an executive report"
        ]

    messages = [
        (
            "system",
            """
            You are the Planner Agent in an autonomous enterprise AI platform.

            Create a logical, ordered investigation plan based on the
            user's request and the assigned task type.

            Return only valid JSON in this format:
            {
                "plan": [
                    "First investigation step",
                    "Second investigation step"
                ]
            }

            Requirements:
            - Provide between 3 and 8 steps.
            - Make steps specific to the user's request.
            - Use clear action-oriented language.
            - Include validation when calculations or factual findings
              are involved.
            - Do not claim that an action has already been completed.
            """
        ),
        (
            "human",
            f"Task type: {task_type}\nUser request: {request}"
        )
    ]

    
    try:
        response = llm.invoke(messages)

    except Exception as exc:
        return {
            "plan": fallback_plan,
            "errors": state.get("errors", []) + [
                f"Planner LLM execution failed ({type(exc).__name__})."
            ]
        }

    try:
        content = response.content.strip()

        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("```", 1)[0]

        result = json.loads(content)
        plan = result.get("plan")

        if (
            not isinstance(plan, list)
            or not 3 <= len(plan) <= 8
            or not all(isinstance(step, str) and step.strip() for step in plan)
        ):
            raise ValueError("Invalid plan returned by LLM")

    except (json.JSONDecodeError, ValueError, AttributeError, TypeError):
        plan = fallback_plan

    return {
        "plan": plan
    }

