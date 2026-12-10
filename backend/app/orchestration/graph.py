from langgraph.graph import StateGraph, START, END

from app.orchestration.state import EnterpriseState
from app.agents.supervisor import supervisor_agent
from app.agents.planner import planning_agent
from app.agents.researcher import research_agent
from app.agents.analyst import analyst_agent
from app.agents.validator import validation_agent
from app.agents.reporter import reporting_agent
from app.agents.tool_selector import tool_selector_agent
from app.agents.database_responder import database_responder_agent


def build_enterprise_graph():
    workflow = StateGraph(EnterpriseState)

    workflow.add_node("supervisor", supervisor_agent)
    workflow.add_node("planner", planning_agent)
    workflow.add_node("tool_selector", tool_selector_agent)
    workflow.add_node("researcher", research_agent)
    workflow.add_node("database_responder", database_responder_agent)
    workflow.add_node("analyst", analyst_agent)
    workflow.add_node("validator", validation_agent)
    workflow.add_node("reporter", reporting_agent)

    workflow.add_edge(START, "supervisor")
    workflow.add_edge("supervisor", "planner")
    workflow.add_edge("planner", "tool_selector")
    workflow.add_edge("tool_selector", "researcher")

    def research_router(state: EnterpriseState):
        if state.get("errors"):
            return END

        if state.get("task_type") == "database_query":
            return "database_responder"

        return "analyst"

    workflow.add_conditional_edges(
        "researcher",
        research_router,
        {
            "database_responder": "database_responder",
            "analyst": "analyst",
            END: END
        }
    )

    workflow.add_edge("database_responder", END)

    workflow.add_edge("analyst", "validator")

    def validation_router(state: EnterpriseState):
        if state.get("validation", {}).get("passed", False):
            return "reporter"

        return END

    workflow.add_conditional_edges(
        "validator",
        validation_router,
        {
            "reporter": "reporter",
            END: END
        }
    )

    workflow.add_edge("reporter", END)

    return workflow.compile()


enterprise_graph = build_enterprise_graph()


def run_investigation(request: str) -> dict:
    initial_state = {
        "request": request,
        "errors": []
    }

    return enterprise_graph.invoke(initial_state)
