
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { useCallback, useEffect, useState } from 'react'
import { api, isDemoMode, type Investigation } from './services/api'
import './App.css'

type Page = 'overview' | 'new' | 'history' | 'report' | 'settings'

function App() {
  const [activePage, setActivePage] = useState<Page>('overview')
  const [investigations, setInvestigations] = useState<Investigation[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [requestText, setRequestText] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState('')
  const [selectedInvestigation, setSelectedInvestigation] =
    useState<Investigation | null>(null)

  const loadInvestigations = useCallback(async () => {
    try {
      setLoading(true)
      setError('')

      const result = await api.getInvestigations(10, 0)

      setInvestigations(result.items)
      setTotal(result.total)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Failed to load investigations',
      )
    } finally {
      setLoading(false)
    }
  }, [])

  const handleCreateInvestigation = async () => {
    if (requestText.trim().length < 10) {
      setSubmitError('Please enter at least 10 characters.')
      return
    }

    try {
      setSubmitting(true)
      setSubmitError('')

      const result = await api.createInvestigation(requestText.trim())

      await loadInvestigations()

      setRequestText('')
      setSelectedInvestigation(result)
      setActivePage('report')
    } catch (err) {
      setSubmitError(
        err instanceof Error ? err.message : 'Investigation failed.',
      )
    } finally {
      setSubmitting(false)
    }
  }

  const handleViewReport = (item: Investigation) => {
    setSelectedInvestigation(item)
    setActivePage('report')
  }

  useEffect(() => {
    void loadInvestigations()
  }, [loadInvestigations])

  const navigation = [
    { id: 'overview', label: 'Overview', icon: 'O' },
    { id: 'new', label: 'New Investigation', icon: '+' },
    { id: 'history', label: 'Investigation History', icon: 'H' },
    { id: 'settings', label: 'Settings', icon: 'S' },
  ] as const

  const completed = investigations.filter((item) => item.report).length

  const validated = investigations.filter(
    (item) => item.validation?.passed === true,
  ).length

  const currentPageLabel =
    activePage === 'report'
      ? 'Investigation Report'
      : navigation.find((item) => item.id === activePage)?.label

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">E</div>
          <div>
            <div className="brand-name">EnterpriseOS</div>
            <div className="brand-caption">AI INTELLIGENCE PLATFORM</div>
          </div>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map((item) => (
            <button
              key={item.id}
              className={`nav-item ${
                activePage === item.id ? 'active' : ''
              }`}
              onClick={() => setActivePage(item.id)}
            >
              <span className="nav-icon">{item.icon}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot" />
            <span>System operational</span>
          </div>

          <div className="user-profile">
            <div className="avatar">AI</div>
            <div>
              <div className="user-name">Workspace Admin</div>
              <div className="user-role">Administrator</div>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            EnterpriseOS <span>/</span> {currentPageLabel}
          </div>

          <div className="topbar-right">
            <span className="environment-label">{isDemoMode ? 'PUBLIC DEMO' : 'DEVELOPMENT'}</span>
            <div className="topbar-avatar">AI</div>
          </div>
        </header>

        <section className="page-content">

          {/* REPORT VIEWER */}
          {activePage === 'report' && selectedInvestigation && (
            <ReportViewer
              item={selectedInvestigation}
              onBack={() => setActivePage('overview')}
            />
          )}

          {/* OVERVIEW */}
          {activePage === 'overview' && (
            <>
              <div className="page-heading">
                <div>
                  <div className="eyebrow">INTELLIGENCE CENTER</div>
                  <h1>Overview</h1>
                  <p>
                    Monitor enterprise investigations and AI-generated insights.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => setActivePage('new')}
                >
                  + New investigation
                </button>
              </div>

              {error && (
                <div className="error-banner">
                  {error}
                  <button onClick={() => void loadInvestigations()}>
                    Retry
                  </button>
                </div>
              )}

              <div className="metrics-grid">
                <MetricCard
                  label="Total investigations"
                  value={loading ? '-' : String(total)}
                  detail="All saved investigations"
                />

                <MetricCard
                  label="Completed"
                  value={loading ? '-' : String(completed)}
                  detail="Reports generated in latest records"
                />

                <MetricCard
                  label="In progress"
                  value="0"
                  detail="No background jobs tracked"
                />

                <MetricCard
                  label="Validation passed"
                  value={loading ? '-' : String(validated)}
                  detail="Validated project analyses"
                />
              </div>

              <div className="content-card">
                <div className="card-heading">
                  <div>
                    <h2>Recent investigations</h2>
                    <p>Your latest enterprise intelligence activity.</p>
                  </div>

                  <button
                    className="text-button"
                    onClick={() => setActivePage('history')}
                  >
                    View all →
                  </button>
                </div>

                {loading ? (
                  <div className="empty-state">
                    <p>Loading investigation history...</p>
                  </div>
                ) : investigations.length === 0 ? (
                  <div className="empty-state">
                    <div className="empty-icon">i</div>
                    <h3>No investigations yet</h3>
                    <p>
                      Submit an enterprise question to generate an AI-powered
                      analysis and report.
                    </p>

                    <button
                      className="secondary-button"
                      onClick={() => setActivePage('new')}
                    >
                      Create investigation
                    </button>
                  </div>
                ) : (
                  <div className="investigation-list">
                    {investigations.slice(0, 5).map((item) => (
                      <InvestigationRow
                        key={item.id}
                        item={item}
                        onView={() => handleViewReport(item)}
                      />
                    ))}
                  </div>
                )}
              </div>
            </>
          )}

          {/* NEW INVESTIGATION */}
          {activePage === 'new' && (
            <>
              <div className="page-heading">
                <div>
                  <div className="eyebrow">AI WORKFLOW</div>
                  <h1>New Investigation</h1>
                  <p>
                    {isDemoMode
                      ? 'Explore pre-generated enterprise investigations and reports. Live AI execution is disabled in this public demo.'
                      : 'Submit an enterprise question for AI-powered analysis and reporting.'}
                  </p>
                </div>
              </div>

              <div className="content-card investigation-form-card">
                <h2>Investigation request</h2>

                <p className="form-description">
                  Describe the business question or operational challenge
                  you want EnterpriseOS AI to investigate.
                </p>

                <textarea
                  className="investigation-textarea"
                  value={requestText}
                  onChange={(event) => setRequestText(event.target.value)}
                  placeholder="Example: Analyze enterprise project performance, identify budget overruns, delays, and resource utilization risks, and generate an executive report."
                  maxLength={5000}
                  rows={7}
                  disabled={submitting}
                />

                <div className="character-count">
                  {requestText.length}/5000 characters \| Minimum 10
                </div>

                <div className="example-prompts">
                  <h3>Example requests</h3>

                  {[
                    'Analyze project performance, identify budget overruns and delays, and recommend corrective actions.',
                    'Check the database health and connection status.',
                    'Explain how an enterprise AI platform can improve operational decision-making.',
                  ].map((prompt) => (
                    <button
                      key={prompt}
                      className="prompt-option"
                      onClick={() => setRequestText(prompt)}
                      disabled={submitting}
                    >
                      {prompt}
                    </button>
                  ))}
                </div>

                {submitError && (
                  <div className="error-banner">{submitError}</div>
                )}

                <div className="form-actions">
                  <button
                    className="primary-button"
                    onClick={() => void handleCreateInvestigation()}
                    disabled={
                      submitting || isDemoMode || requestText.trim().length < 10
                    }
                  >
                    {submitting
                      ? 'Running investigation...'
                      : isDemoMode ? 'Execution disabled in demo' : 'Run investigation ->'}
                  </button>
                </div>
              </div>
            </>
          )}

          {/* INVESTIGATION HISTORY */}
          {activePage === 'history' && (
            <>
              <div className="page-heading">
                <div>
                  <div className="eyebrow">RECORDS</div>
                  <h1>Investigation History</h1>
                  <p>
                    Review previously executed investigations and reports.
                  </p>
                </div>
              </div>

              {loading ? (
                <div className="content-card empty-state">
                  <p>Loading investigation history...</p>
                </div>
              ) : investigations.length === 0 ? (
                <div className="content-card empty-state">
                  <h3>No investigations found</h3>
                  <p>Your generated investigations will appear here.</p>
                </div>
              ) : (
                <div className="content-card">
                  <div className="investigation-list">
                    {investigations.map((item) => (
                      <InvestigationRow
                        key={item.id}
                        item={item}
                        onView={() => handleViewReport(item)}
                      />
                    ))}
                  </div>
                </div>
              )}
            </>
          )}

          {/* SETTINGS */}
          {activePage === 'settings' && (
            <PagePlaceholder
              eyebrow="CONFIGURATION"
              title="Settings"
              description="Manage workspace and platform configuration."
            />
          )}

        </section>
      </main>
    </div>
  )
}

function MetricCard({
  label,
  value,
  detail,
}: {
  label: string
  value: string
  detail: string
}) {
  return (
    <div className="metric-card">
      <div className="metric-label">{label}</div>
      <div className="metric-value">{value}</div>
      <div className="metric-detail">{detail}</div>
    </div>
  )
}

function InvestigationRow({
  item,
  onView,
}: {
  item: Investigation
  onView: () => void
}) {
  const date = new Date(item.created_at).toLocaleString()

  return (
    <div className="investigation-row">
      <div className="investigation-main">
        <h3>{item.request}</h3>
        <span>{item.task_type.replaceAll('_', ' ')}</span>
      </div>

      <div className="investigation-meta">
        <span>{date}</span>
        <span className="record-status">Report generated</span>

        <button
          className="secondary-button"
          onClick={onView}
        >
          View report →
        </button>
      </div>
    </div>
  )
}

function ReportViewer({
  item,
  onBack,
}: {
  item: Investigation
  onBack: () => void
}) {
  const validationPassed = item.validation?.passed === true

  const validationStatus =
    item.validation?.status === 'not_applicable'
      ? 'Not applicable'
      : validationPassed
        ? 'Passed'
        : 'Not passed'

  return (
    <div className="report-page">
      <div className="page-heading">
        <div>
          <div className="eyebrow">GENERATED INTELLIGENCE REPORT</div>
          <h1>Investigation Report</h1>
          <p>{item.request}</p>
        </div>

        <button className="secondary-button" onClick={onBack}>
          ← Back to overview
        </button>
      </div>

      <div className="report-meta-grid">
        <div className="metric-card">
          <div className="metric-label">Workflow type</div>
          <div className="report-meta-value">
            {item.task_type.replaceAll('_', ' ')}
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-label">Validation</div>
          <div className="report-meta-value">{validationStatus}</div>
        </div>

        <div className="metric-card">
          <div className="metric-label">Generated</div>
          <div className="report-meta-value">
            {new Date(item.created_at).toLocaleString()}
          </div>
        </div>
      </div>

      <div className="content-card report-content">
        <div className="report-section-heading">
          <h2>Executive report</h2>
          <span className="record-status">Generated</span>
        </div>

        <article className="markdown-report">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {item.report || 'No report content is available.'}
          </ReactMarkdown>
        </article>
      </div>

      <div className="content-card report-content">
        <h2>Execution plan</h2>

        <ol className="execution-plan">
          {item.plan.map((step, index) => (
            <li key={index}>{step}</li>
          ))}
        </ol>
      </div>

      <div className="content-card report-content">
        <h2>Validation details</h2>

        <p className="validation-description">
          {item.validation?.reason ||
            (validationPassed
              ? 'The analysis passed independent validation.'
              : 'Review the validation details for this investigation.')}
        </p>

        <div className="validation-status">
          Status: <strong>{validationStatus}</strong>
        </div>
      </div>
    </div>
  )
}

function PagePlaceholder({
  eyebrow,
  title,
  description,
}: {
  eyebrow: string
  title: string
  description: string
}) {
  return (
    <div className="page-heading">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
    </div>
  )
}

export default App
