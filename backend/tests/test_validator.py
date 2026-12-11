
import pytest

from app.agents.validator import validation_agent


def make_evidence(
    project_id="PRJ-001",
    budget=100000,
    actual_spend=110000,
    delay_days=20
):
    return {
        "project_id": project_id,
        "budget": budget,
        "actual_spend": actual_spend,
        "delay_days": delay_days
    }


def make_analysis(
    project_id="PRJ-001",
    variance=10000,
    percentage=10.0,
    delay=20,
    risk="High"
):
    return {
        "projects": [
            {
                "project_id": project_id,
                "budget_variance": variance,
                "budget_variance_percentage": percentage,
                "delay_days": delay,
                "risk_level": risk
            }
        ]
    }


def test_valid_analysis_passes_validation():
    result = validation_agent({
        "evidence": [make_evidence()],
        "analysis": make_analysis()
    })

    assert result["validation"]["passed"] is True
    assert result["validation"]["total_projects_checked"] == 1
    assert result["validation"]["errors"] == []
    assert result["errors"] == []


@pytest.mark.parametrize(
    "analysis,expected_error",
    [
        (
            make_analysis(variance=9000),
            "Budget variance mismatch"
        ),
        (
            make_analysis(percentage=9.0),
            "Budget percentage mismatch"
        ),
        (
            make_analysis(delay=25),
            "Delay mismatch"
        ),
        (
            make_analysis(risk="Critical"),
            "Risk classification mismatch"
        )
    ]
)
def test_validation_detects_incorrect_analysis(
    analysis,
    expected_error
):
    result = validation_agent({
        "evidence": [make_evidence()],
        "analysis": analysis
    })

    assert result["validation"]["passed"] is False
    assert any(
        expected_error in error
        for error in result["validation"]["errors"]
    )


def test_missing_source_evidence_is_detected():
    result = validation_agent({
        "evidence": [],
        "analysis": make_analysis()
    })

    assert result["validation"]["passed"] is False
    assert result["validation"]["errors"] == [
        "PRJ-001: Missing source evidence"
    ]


def test_multiple_validation_errors_are_collected():
    result = validation_agent({
        "evidence": [make_evidence()],
        "analysis": make_analysis(
            variance=5000,
            percentage=5.0,
            delay=30,
            risk="Critical"
        )
    })

    errors = result["validation"]["errors"]

    assert result["validation"]["passed"] is False
    assert len(errors) == 4


def test_empty_analysis_passes_validation():
    result = validation_agent({
        "evidence": [],
        "analysis": {"projects": []}
    })

    assert result["validation"]["passed"] is True
    assert result["validation"]["total_projects_checked"] == 0
    assert result["validation"]["errors"] == []


def test_zero_budget_validation():
    evidence = make_evidence(
        budget=0,
        actual_spend=5000,
        delay_days=0
    )

    analysis = make_analysis(
        variance=5000,
        percentage=0,
        delay=0,
        risk="Moderate"
    )

    result = validation_agent({
        "evidence": [evidence],
        "analysis": analysis
    })

    assert result["validation"]["passed"] is True


def test_existing_errors_are_replaced_by_validation_errors():
    result = validation_agent({
        "evidence": [make_evidence()],
        "analysis": make_analysis(variance=5000)
    })

    assert result["errors"] == result["validation"]["errors"]
    assert result["validation"]["passed"] is False
