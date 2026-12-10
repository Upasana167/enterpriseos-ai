from app.orchestration.state import EnterpriseState


def validation_agent(state: EnterpriseState) -> dict:
    evidence = state.get("evidence", [])
    analysis = state.get("analysis", {})

    evidence_by_id = {
        item["project_id"]: item for item in evidence
    }

    errors = []

    for result in analysis.get("projects", []):
        project_id = result["project_id"]
        source = evidence_by_id.get(project_id)

        if source is None:
            errors.append(
                f"{project_id}: Missing source evidence"
            )
            continue

        budget = source["budget"]
        actual_spend = source["actual_spend"]
        delay = source["delay_days"]

        variance = actual_spend - budget
        variance_percentage = (
            variance / budget * 100 if budget else 0
        )

        if result["budget_variance"] != variance:
            errors.append(
                f"{project_id}: Budget variance mismatch"
            )

        if result["budget_variance_percentage"] != round(
            variance_percentage, 2
        ):
            errors.append(
                f"{project_id}: Budget percentage mismatch"
            )

        if result["delay_days"] != delay:
            errors.append(
                f"{project_id}: Delay mismatch"
            )

        if delay > 30 or variance_percentage > 10:
            expected_risk = "Critical"
        elif delay > 15 or variance_percentage > 5:
            expected_risk = "High"
        else:
            expected_risk = "Moderate"

        if result["risk_level"] != expected_risk:
            errors.append(
                f"{project_id}: Risk classification mismatch"
            )

    validation = {
        "passed": len(errors) == 0,
        "total_projects_checked": len(
            analysis.get("projects", [])
        ),
        "errors": errors
    }

    return {
        "validation": validation,
        "errors": errors
    }
