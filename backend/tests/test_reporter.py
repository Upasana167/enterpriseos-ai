
import pytest

from app.agents import reporter


def make_state(
    validation_passed=True,
    llm_response=None
):
    return {
        "request": "Analyse project performance",
        "analysis": {
            "total_projects": 2,
            "critical_projects": 1,
            "high_risk_projects": 1,
            "moderate_risk_projects": 0,
            "projects": [
                {
                    "project_id": "PRJ-001",
                    "project_name": "Apollo",
                    "risk_level": "Critical",
                    "budget_variance": 26000,
                    "budget_variance_percentage": 5.2,
                    "delay_days": 35,
                    "resource_utilization": 62,
                    "risk_reasons": [
                        "Project delayed by more than 30 days"
                    ]
                },
                {
                    "project_id": "PRJ-002",
                    "project_name": "Atlas",
                    "risk_level": "High",
                    "budget_variance": 20000,
                    "budget_variance_percentage": 6.0,
                    "delay_days": 20,
                    "resource_utilization": 70,
                    "risk_reasons": [
                        "Project delay exceeds 15 days"
                    ]
                }
            ],
            "insights": {
                "total_budget": 500000,
                "total_actual_spend": 546000,
                "total_budget_variance": 46000,
                "average_resource_utilization": 66,
                "highest_risk_project": "Apollo"
            }
        },
        "validation": {
            "passed": validation_passed,
            "total_projects_checked": 2,
            "errors": ["Budget variance mismatch"]
            if not validation_passed else []
        }
    }


class MockLLM:
    def __init__(self, content=None, error=None):
        self.content = content
        self.error = error

    def invoke(self, messages):
        if self.error:
            raise self.error

        class Response:
            def __init__(self, content):
                self.content = content

        return Response(self.content)


def test_report_generation_with_valid_llm_response(monkeypatch):
    monkeypatch.setattr(
        reporter,
        "llm",
        MockLLM(
            '{"executive_summary": "Portfolio requires attention.", '
            '"key_findings": ["Apollo is critically delayed."], '
            '"recommendations": ["Review Apollo immediately."]}'
        )
    )

    result = reporter.reporting_agent(make_state())

    report = result["report"]

    assert "# Enterprise Project Performance Report" in report
    assert "Portfolio requires attention." in report
    assert "Apollo is critically delayed." in report
    assert "Review Apollo immediately." in report
    assert "Status: PASSED" in report


def test_report_contains_portfolio_metrics(monkeypatch):
    monkeypatch.setattr(
        reporter,
        "llm",
        MockLLM(
            '{"executive_summary": "Summary.", '
            '"key_findings": [], '
            '"recommendations": []}'
        )
    )

    result = reporter.reporting_agent(make_state())

    report = result["report"]

    assert "Total projects: 2" in report
    assert "Critical projects: 1" in report
    assert "High-risk projects: 1" in report
    assert "Total budget: 500000" in report
    assert "Actual spend: 546000" in report
    assert "Budget variance: 46000" in report


def test_report_contains_project_risk_details(monkeypatch):
    monkeypatch.setattr(
        reporter,
        "llm",
        MockLLM(
            '{"executive_summary": "Summary.", '
            '"key_findings": [], '
            '"recommendations": []}'
        )
    )

    result = reporter.reporting_agent(make_state())

    report = result["report"]

    assert "Apollo (PRJ-001)" in report
    assert "Risk: Critical" in report
    assert "Budget overrun: 5.2%" in report
    assert "Delay: 35 days" in report
    assert "Resource utilization: 62%" in report


def test_report_generation_blocked_when_validation_fails(monkeypatch):
    class UnexpectedLLM:
        def invoke(self, messages):
            raise AssertionError("LLM must not be called")

    monkeypatch.setattr(
        reporter,
        "llm",
        UnexpectedLLM()
    )

    result = reporter.reporting_agent(
        make_state(validation_passed=False)
    )

    report = result["report"]

    assert "REPORT GENERATION BLOCKED" in report
    assert "validation agent identified issues" in report
    assert "Budget variance mismatch" in report


@pytest.mark.parametrize(
    "content",
    [
        "invalid json",
        '{"executive_summary": "Summary."}',
        '{"executive_summary": "", "key_findings": [], "recommendations": []}',
        '{"executive_summary": "Summary.", "key_findings": "invalid", "recommendations": []}',
        '{"executive_summary": "Summary.", "key_findings": [], "recommendations": [123]}',
    ]
)
def test_invalid_llm_response_uses_fallback(monkeypatch, content):
    monkeypatch.setattr(
        reporter,
        "llm",
        MockLLM(content)
    )

    result = reporter.reporting_agent(make_state())

    report = result["report"]

    assert "1 critical-risk projects were identified" in report
    assert "Total budget variance: 46000" in report
    assert "Prioritize investigation of critical-risk projects." in report


def test_llm_api_failure_uses_fallback(monkeypatch):
    monkeypatch.setattr(
        reporter,
        "llm",
        MockLLM(error=RuntimeError("API unavailable"))
    )

    result = reporter.reporting_agent(make_state())

    assert "1 critical-risk projects were identified" in result["report"]
    assert "Review budget overruns and project delays." in result["report"]


def test_markdown_json_response_is_supported(monkeypatch):
    monkeypatch.setattr(
        reporter,
        "llm",
        MockLLM(
            '```json\n'
            '{"executive_summary": "Markdown response works.", '
            '"key_findings": [], '
            '"recommendations": []}'
            '\n```'
        )
    )

    result = reporter.reporting_agent(make_state())

    assert "Markdown response works." in result["report"]
