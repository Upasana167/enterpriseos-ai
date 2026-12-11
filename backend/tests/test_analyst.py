
import pytest

from app.agents.analyst import analyst_agent


def make_project(
    project_id="PRJ-001",
    name="Apollo",
    budget=100000,
    actual_spend=110000,
    delay_days=20,
    utilization=75
):
    return {
        "project_id": project_id,
        "project_name": name,
        "budget": budget,
        "actual_spend": actual_spend,
        "delay_days": delay_days,
        "resource_utilization": utilization
    }


def test_budget_variance_calculation():
    result = analyst_agent({
        "evidence": [
            make_project(
                budget=100000,
                actual_spend=110000,
                delay_days=0
            )
        ]
    })

    project = result["analysis"]["projects"][0]

    assert project["budget_variance"] == 10000
    assert project["budget_variance_percentage"] == 10.0


@pytest.mark.parametrize(
    "delay,spend,risk",
    [
        (31, 100000, "Critical"),
        (0, 111000, "Critical"),
        (20, 100000, "High"),
        (0, 106000, "High"),
        (15, 105000, "Moderate"),
        (0, 100000, "Moderate"),
    ]
)
def test_risk_classification(delay, spend, risk):
    result = analyst_agent({
        "evidence": [
            make_project(
                budget=100000,
                actual_spend=spend,
                delay_days=delay
            )
        ]
    })

    assert result["analysis"]["projects"][0]["risk_level"] == risk


def test_risk_reasons_are_generated():
    result = analyst_agent({
        "evidence": [
            make_project(
                budget=100000,
                actual_spend=112000,
                delay_days=35
            )
        ]
    })

    reasons = result["analysis"]["projects"][0]["risk_reasons"]

    assert "Project delayed by more than 30 days" in reasons
    assert "Budget overrun exceeds 10%" in reasons


def test_projects_are_sorted_by_risk_priority():
    evidence = [
        make_project("PRJ-001", "Moderate", 100000, 100000, 0),
        make_project("PRJ-002", "High", 100000, 106000, 0),
        make_project("PRJ-003", "Critical", 100000, 100000, 31),
    ]

    result = analyst_agent({"evidence": evidence})

    projects = result["analysis"]["projects"]

    assert [p["project_name"] for p in projects] == [
        "Critical",
        "High",
        "Moderate"
    ]


def test_aggregate_insights():
    evidence = [
        make_project("PRJ-001", "Apollo", 100000, 110000, 10, 60),
        make_project("PRJ-002", "Atlas", 200000, 220000, 20, 80),
    ]

    result = analyst_agent({"evidence": evidence})

    analysis = result["analysis"]
    insights = analysis["insights"]

    assert analysis["total_projects"] == 2
    assert analysis["critical_projects"] == 0
    assert analysis["high_risk_projects"] == 2
    assert analysis["moderate_risk_projects"] == 0

    assert insights["total_budget"] == 300000
    assert insights["total_actual_spend"] == 330000
    assert insights["total_budget_variance"] == 30000
    assert insights["average_resource_utilization"] == 70
    assert insights["highest_risk_project"] == "Atlas"


def test_empty_evidence():
    result = analyst_agent({"evidence": []})

    analysis = result["analysis"]
    insights = analysis["insights"]

    assert analysis["total_projects"] == 0
    assert analysis["projects"] == []
    assert analysis["critical_projects"] == 0
    assert analysis["high_risk_projects"] == 0
    assert analysis["moderate_risk_projects"] == 0

    assert insights["total_budget"] == 0
    assert insights["total_actual_spend"] == 0
    assert insights["total_budget_variance"] == 0
    assert insights["average_resource_utilization"] == 0
    assert insights["highest_risk_project"] is None


def test_zero_budget_does_not_cause_division_error():
    result = analyst_agent({
        "evidence": [
            make_project(
                budget=0,
                actual_spend=5000,
                delay_days=0
            )
        ]
    })

    project = result["analysis"]["projects"][0]

    assert project["budget_variance"] == 5000
    assert project["budget_variance_percentage"] == 0
    assert project["risk_level"] == "Moderate"
