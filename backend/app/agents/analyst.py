from app.orchestration.state import EnterpriseState


def analyst_agent(state: EnterpriseState) -> dict:
    evidence = state.get("evidence", [])

    project_analysis = []

    for item in evidence:
        budget = item["budget"]
        actual_spend = item["actual_spend"]

        variance = actual_spend - budget
        variance_percentage = (
            (variance / budget) * 100 if budget else 0
        )

        delay = item["delay_days"]
        utilization = item["resource_utilization"]

        if delay > 30 or variance_percentage > 10:
            risk = "Critical"
        elif delay > 15 or variance_percentage > 5:
            risk = "High"
        else:
            risk = "Moderate"

        risk_reasons = []

        if delay > 30:
            risk_reasons.append(
                "Project delayed by more than 30 days"
            )

        if variance_percentage > 10:
            risk_reasons.append(
                "Budget overrun exceeds 10%"
            )

        if 15 < delay <= 30:
            risk_reasons.append(
                "Project delay exceeds 15 days"
            )

        if 5 < variance_percentage <= 10:
            risk_reasons.append(
                "Budget overrun exceeds 5%"
            )

        project_analysis.append({
            "project_id": item["project_id"],
            "project_name": item["project_name"],
            "budget": budget,
            "actual_spend": actual_spend,
            "budget_variance": variance,
            "budget_variance_percentage": round(
                variance_percentage, 2
            ),
            "delay_days": delay,
            "resource_utilization": utilization,
            "risk_level": risk,
            "risk_reasons": risk_reasons
        })

    risk_priority = {
        "Critical": 3,
        "High": 2,
        "Moderate": 1
    }

    project_analysis.sort(
        key=lambda project: (
            risk_priority[project["risk_level"]],
            project["delay_days"],
            project["budget_variance_percentage"]
        ),
        reverse=True
    )

    total_projects = len(project_analysis)

    insights = {
        "total_budget": sum(p["budget"] for p in project_analysis),
        "total_actual_spend": sum(
            p["actual_spend"] for p in project_analysis
        ),
        "total_budget_variance": sum(
            p["budget_variance"] for p in project_analysis
        ),
        "average_resource_utilization": round(
            sum(p["resource_utilization"] for p in project_analysis)
            / total_projects, 2
        ) if total_projects else 0,
        "highest_risk_project": (
            project_analysis[0]["project_name"]
            if project_analysis else None
        )
    }

    return {
        "analysis": {
            "total_projects": total_projects,
            "critical_projects": sum(
                p["risk_level"] == "Critical"
                for p in project_analysis
            ),
            "high_risk_projects": sum(
                p["risk_level"] == "High"
                for p in project_analysis
            ),
            "moderate_risk_projects": sum(
                p["risk_level"] == "Moderate"
                for p in project_analysis
            ),
            "projects": project_analysis,
            "insights": insights
        }
    }
