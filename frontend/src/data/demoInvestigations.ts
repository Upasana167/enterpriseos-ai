import type { Investigation } from '../services/api'

export const demoInvestigations: Investigation[] = [
  {
    id: 'demo-project-001',
    request:
      'Analyze enterprise project performance, identify budget overruns and delivery delays, and recommend corrective actions.',
    task_type: 'project_performance',
    plan: [
      'Retrieve project portfolio performance data.',
      'Evaluate budget utilization and schedule variance.',
      'Identify projects with elevated delivery and financial risks.',
      'Independently validate calculated metrics.',
      'Generate an executive report with corrective recommendations.',
    ],
    analysis: {
      total_projects: 4,
      critical_projects: 1,
      high_risk_projects: 1,
      moderate_risk_projects: 2,
      average_budget_variance: 8.4,
    },
    validation: {
      passed: true,
      status: 'passed',
      reason:
        'Independent validation confirmed the reported budget and schedule calculations against the available sample evidence.',
    },
    report: `# Executive Project Performance Report

## Executive Summary

The sample portfolio contains four projects with varying levels of financial and delivery risk. One project requires immediate management attention.

## Key Findings

| Indicator | Result |
|---|---:|
| Projects reviewed | 4 |
| Critical-risk projects | 1 |
| High-risk projects | 1 |
| Moderate-risk projects | 2 |
| Average budget variance | 8.4% |

## Risk Assessment

- **Critical:** One project shows significant schedule and budget pressure.
- **High:** One project requires closer monitoring of cost and delivery commitments.
- **Moderate:** Two projects remain within manageable operating ranges.

## Recommended Actions

1. Conduct a focused review of the critical project.
2. Reforecast cost-to-complete and delivery dates.
3. Assign owners to corrective actions.
4. Review portfolio risk indicators weekly.

## Conclusion

Management attention should focus on early intervention, reliable forecasting, and consistent portfolio-level monitoring.

*Demo report based on synthetic sample data.*`,
    created_at: '2026-12-12T09:30:00Z',
  },
  {
    id: 'demo-database-002',
    request:
      'Check the database health, inspect available tables, and summarize the operational data environment.',
    task_type: 'database_query',
    plan: [
      'Check database connectivity.',
      'Inspect the available database tables.',
      'Review table metadata and record availability.',
      'Summarize the findings and operational considerations.',
    ],
    analysis: {
      connection_status: 'Healthy',
      database_type: 'PostgreSQL',
      tables_inspected: 4,
      query_access: 'Read-only demonstration',
    },
    validation: {
      passed: true,
      status: 'passed',
      reason:
        'The demonstration response contains consistent sample database inspection results.',
    },
    report: `# Database Health Report

## Executive Summary

The demonstration database inspection indicates a healthy PostgreSQL environment.

## Inspection Results

| Check | Demonstration result |
|---|---|
| Database connectivity | Healthy |
| Database engine | PostgreSQL |
| Tables inspected | 4 |
| Query access | Read-only demonstration |

## Operational Considerations

- Monitor database connectivity and response times.
- Review table growth and storage utilization.
- Apply least-privilege access controls.
- Maintain backup and recovery procedures.

## Conclusion

The sample inspection demonstrates how EnterpriseOS AI can organize database health information into an operational summary.

*Demo report based on synthetic sample data. No live database was queried.*`,
    created_at: '2026-12-11T14:15:00Z',
  },
  {
    id: 'demo-enterprise-003',
    request:
      'Explain how an enterprise intelligence platform can improve operational decision-making across business functions.',
    task_type: 'general_enterprise_query',
    plan: [
      'Identify the enterprise decision-making challenge.',
      'Map relevant operational information sources.',
      'Evaluate opportunities for cross-functional intelligence.',
      'Develop an actionable recommendation framework.',
    ],
    analysis: {
      focus_areas: [
        'Operational visibility',
        'Cross-functional intelligence',
        'Risk identification',
        'Decision support',
      ],
      recommendation_count: 4,
    },
    validation: {
      passed: true,
      status: 'passed',
      reason:
        'The demonstration report covers the requested decision-support areas and provides actionable recommendations.',
    },
    report: `# Enterprise Decision Intelligence

## Executive Summary

Enterprise intelligence platforms can help organizations connect operational information, identify emerging risks, and support more consistent management decisions.

## Opportunity Areas

### 1. Operational Visibility
Bring relevant operational indicators into a consolidated view.

### 2. Cross-functional Intelligence
Connect information across finance, projects, operations, and resources.

### 3. Risk Identification
Highlight unusual trends and potential delivery or financial risks.

### 4. Decision Support
Translate business questions into structured analysis and recommendations.

## Recommended Approach

1. Identify priority business decisions.
2. Connect relevant and authorized data sources.
3. Define measurable performance indicators.
4. Introduce validation and governance controls.
5. Continuously evaluate decision quality.

## Conclusion

The value of enterprise intelligence comes from connecting reliable information to actionable business decisions.

*Demo report based on illustrative enterprise scenarios.*`,
    created_at: '2026-12-10T10:00:00Z',
  },
]
