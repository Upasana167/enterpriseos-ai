
import json

from app.core.llm import llm
from app.orchestration.state import EnterpriseState


def supervisor_agent(state: EnterpriseState) -> dict:
    request = state["request"]

    messages = [
        (
            "system",
            """
            You are the Supervisor Agent in an enterprise AI platform.

            Classify the user's request into exactly one task type.

            Available task types:

            - project_performance
            - database_query
            - general_enterprise_query

            Classification rules:

            1. Use project_performance for requests involving:
               project status, budget, financial variance, delays,
               resource utilization, project risks, or project health.

            2. Use database_query for requests explicitly involving:
               database health, database connectivity, database tables,
               database schema, or reading database records.

            3. Use general_enterprise_query for all other requests.

            Return only valid JSON in this format:

            {
                "task_type": "project_performance"
            }
            """
        ),
        ("human", request)
    ]

    response = llm.invoke(messages)

    try:
        result = json.loads(response.content)
        task_type = result.get("task_type")

        if task_type not in {
            "project_performance",
            "database_query",
            "general_enterprise_query"
        }:
            raise ValueError("Invalid task type")

    except (json.JSONDecodeError, ValueError, AttributeError):
        task_type = "general_enterprise_query"

    return {
        "task_type": task_type
    }
