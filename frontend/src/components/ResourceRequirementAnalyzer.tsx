import React, { useEffect, useState } from 'react'
import {
  AlertTriangle,
  CheckCircle2,
  ClipboardList,
  ExternalLink,
  FileUp,
  PlusCircle,
  ShieldCheck,
  XCircle,
} from 'lucide-react'
import { api, safeHttpUrl } from '../services/api'
import type {
  ApprovedResourceRecord,
  ProjectAnalysisData,
  ResourceRequirementReport,
  ResourceSubmission,
  ResourceType,
  ResourceValidationResult,
} from '../types'

interface ResourceRequirementAnalyzerProps {
  data: ProjectAnalysisData
}

interface PendingReviewItem {
  id: string
  submission: ResourceSubmission
  validation: ResourceValidationResult
  status: 'pending' | 'approved' | 'dismissed'
  retrievalVerified?: boolean
  error?: string
}

const MAX_CLIENT_FILE_BYTES = 5 * 1024 * 1024
const ALLOWED_EXTS = ['.pdf', '.csv', '.json', '.xlsx', '.xls']

export const ResourceRequirementAnalyzer: React.FC<ResourceRequirementAnalyzerProps> = ({ data }) => {
  const [report, setReport] = useState<ResourceRequirementReport | null>(null)
  const [loadedForTitle, setLoadedForTitle] = useState<string | null>(null)
  const [approvedRecords, setApprovedRecords] = useState<ApprovedResourceRecord[]>([])
  const loadingReport = loadedForTitle !== `${data.project_id || ''}:${data.title}`

  // Submission form state
  const [resourceType, setResourceType] = useState<ResourceType>('paper')
  const [title, setTitle] = useState('')
  const [url, setUrl] = useState('')
  const [doi, setDoi] = useState('')
  const [authors, setAuthors] = useState('')
  const [year, setYear] = useState('')
  const [license, setLicense] = useState('')
  const [description, setDescription] = useState('')
  const [fileMeta, setFileMeta] = useState<{
    filename: string
    file_size_bytes: number
    row_count?: number
    columns?: string[]
  } | null>(null)
  const [fileNote, setFileNote] = useState<string | null>(null)

  const [isValidating, setIsValidating] = useState(false)
  const [approvingId, setApprovingId] = useState<string | null>(null)
  const [formError, setFormError] = useState<string | null>(null)
  const [reviewQueue, setReviewQueue] = useState<PendingReviewItem[]>([])

  useEffect(() => {
    const key = `${data.project_id || ''}:${data.title}`
    if (typeof api.getResourceRequirements !== 'function' || typeof api.getApprovedResources !== 'function') {
      return
    }
    let active = true
    Promise.all([api.getResourceRequirements(data), api.getApprovedResources()])
      .then(([reqReport, approved]) => {
        if (!active) return
        setReport(reqReport)
        setApprovedRecords(approved.records || [])
      })
      .catch(() => {
        if (active) setReport(null)
      })
      .finally(() => {
        if (active) setLoadedForTitle(key)
      })
    return () => {
      active = false
    }
  }, [data])

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    setFileNote(null)
    setFormError(null)
    const file = e.target.files?.[0]
    if (!file) {
      setFileMeta(null)
      return
    }
    const lower = file.name.toLowerCase()
    const ext = ALLOWED_EXTS.find((x) => lower.endsWith(x))
    if (!ext) {
      setFormError(`Unsupported file type. Allowed: ${ALLOWED_EXTS.join(', ')}`)
      setFileMeta(null)
      e.target.value = ''
      return
    }
    if (file.size > MAX_CLIENT_FILE_BYTES) {
      setFormError('File exceeds the 5 MB client inspection limit.')
      setFileMeta(null)
      e.target.value = ''
      return
    }

    let rowCount: number | undefined
    let columns: string[] | undefined

    try {
      if (ext === '.csv') {
        const text = await file.text()
        const lines = text.split(/\r?\n/).filter((l) => l.trim().length > 0)
        if (lines.length > 0) {
          columns = lines[0].split(',').map((h) => h.trim().replace(/^"|"$/g, '')).filter(Boolean).slice(0, 40)
          rowCount = Math.max(0, lines.length - 1)
          setFileNote(`Parsed CSV preview: ${columns.length} column(s), ${rowCount} row(s).`)
        }
      } else if (ext === '.json') {
        const text = await file.text()
        const parsed = JSON.parse(text)
        if (Array.isArray(parsed)) {
          rowCount = parsed.length
          if (parsed[0] && typeof parsed[0] === 'object') {
            columns = Object.keys(parsed[0]).slice(0, 40)
          }
          setFileNote(`Parsed JSON preview: ${rowCount} record(s)${columns ? `, ${columns.length} field(s)` : ''}.`)
        } else if (parsed && typeof parsed === 'object') {
          columns = Object.keys(parsed).slice(0, 40)
          rowCount = 1
          setFileNote(`Parsed JSON object: ${columns.length} top-level key(s).`)
        }
      } else {
        setFileNote(`Selected ${file.name} (${Math.ceil(file.size / 1024)} KB) for metadata registration.`)
      }
    } catch {
      setFileNote(`Selected ${file.name}; preview parsing skipped (provide description/metadata below).`)
    }

    setFileMeta({
      filename: file.name,
      file_size_bytes: file.size,
      row_count: rowCount,
      columns,
    })
    if (!title.trim()) {
      setTitle(file.name.replace(/\.[^.]+$/, '').replace(/[_-]+/g, ' '))
    }
    if (ext === '.pdf' && resourceType !== 'paper') setResourceType('paper')
    if ((ext === '.csv' || ext === '.json' || ext === '.xlsx' || ext === '.xls') && resourceType !== 'dataset') {
      setResourceType('dataset')
    }
  }

  const handleValidate = async (e: React.FormEvent) => {
    e.preventDefault()
    setFormError(null)
    if (!title.trim()) {
      setFormError('Please enter a resource title or select a file first.')
      return
    }

    const submission: ResourceSubmission = {
      resource_type: resourceType,
      title: title.trim(),
      domain: data.domain || 'General AI',
      url: url.trim() || undefined,
      doi: doi.trim() || undefined,
      authors: authors.trim() || undefined,
      year: year.trim() || undefined,
      license: license.trim() || undefined,
      description: description.trim() || undefined,
      filename: fileMeta?.filename,
      file_size_bytes: fileMeta?.file_size_bytes,
      row_count: fileMeta?.row_count,
      columns: fileMeta?.columns,
      project_title: data.title,
      project_description: data.description,
    }

    setIsValidating(true)
    try {
      const validation = await api.validateResource(submission)
      setReviewQueue((prev) => [
        {
          id: `${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
          submission,
          validation,
          status: 'pending',
        },
        ...prev,
      ])
      setTitle('')
      setUrl('')
      setDoi('')
      setAuthors('')
      setYear('')
      setLicense('')
      setDescription('')
      setFileMeta(null)
      setFileNote(null)
    } catch (err: any) {
      setFormError(err?.message || 'Unable to validate resource.')
    } finally {
      setIsValidating(false)
    }
  }

  const handleApprove = async (item: PendingReviewItem) => {
    setApprovingId(item.id)
    try {
      const res = await api.approveResource(item.submission)
      setReviewQueue((prev) =>
        prev.map((q) =>
          q.id === item.id ? { ...q, status: 'approved', retrievalVerified: res.retrieval_verified, error: undefined } : q
        )
      )
      setApprovedRecords((prev) => [res.record, ...prev])
    } catch (err: any) {
      setReviewQueue((prev) =>
        prev.map((q) => (q.id === item.id ? { ...q, error: err?.message || 'Approval failed.' } : q))
      )
    } finally {
      setApprovingId(null)
    }
  }

  const handleDismiss = (id: string) => {
    setReviewQueue((prev) => prev.map((q) => (q.id === id ? { ...q, status: 'dismissed' } : q)))
  }

  // Final Resource Report counters
  const totalRecommended = report?.recommended_counts.total ?? 0
  const providedCount = reviewQueue.length
  const verifiedCount = reviewQueue.filter(
    (q) => q.validation.validation_status === 'verified_ready' || q.validation.validation_status === 'needs_review'
  ).length
  const duplicateCount = reviewQueue.filter((q) => q.validation.validation_status === 'duplicate').length
  const sessionApprovedCount = reviewQueue.filter((q) => q.status === 'approved').length

  return (
    <section className="card" id="resource-analyzer">
      <div className="card-header-styled">
        <div className="card-title-group">
          <ClipboardList className="card-title-icon" size={24} />
          <h2>Project Resource Requirement Analyzer</h2>
        </div>
        <span className="card-tag">Approval-Gated</span>
      </div>

      {loadingReport ? (
        <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
          Building complexity-scaled resource requirements for {data.domain}...
        </p>
      ) : report ? (
        <>
          <p style={{ color: 'var(--text-body)', fontSize: '0.92rem', lineHeight: 1.6, marginBottom: '1rem' }}>
            Based on <strong>{report.domain}</strong> ({report.complexity_level} complexity, {report.complexity_score}/100),
            below is the recommended resource plan. No resource is added or indexed until you explicitly review and approve it.
          </p>

          {/* Resource Summary Table */}
          <div className="styled-table-container" style={{ marginBottom: '1.5rem' }}>
            <table className="styled-table">
              <thead>
                <tr>
                  <th>Resource Category</th>
                  <th>Recommended Quantity</th>
                  <th>Currently Matched</th>
                  <th>Priority</th>
                </tr>
              </thead>
              <tbody>
                {report.summary_table.map((row) => {
                  const matched =
                    row.category === 'Research papers'
                      ? report.recommended_counts.papers
                      : row.category === 'Datasets'
                        ? report.recommended_counts.datasets
                        : row.category === 'Algorithms'
                          ? report.recommended_counts.algorithms
                          : row.category === 'Technologies'
                            ? report.recommended_counts.technologies
                            : report.recommended_counts.additional_tools
                  return (
                    <tr key={row.category}>
                      <td style={{ fontWeight: 600, color: 'var(--text-main)' }}>{row.category}</td>
                      <td>{row.recommended_quantity}</td>
                      <td>{matched}</td>
                      <td>
                        <span className={`badge ${row.priority === 'Essential' ? 'badge-kb' : 'badge-reasoning'}`}>
                          {row.priority}
                        </span>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>

          {/* Domain-Tailored Additional Resources */}
          <div style={{ marginBottom: '1.5rem' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.75rem' }}>
              Additional Domain Resources (Metrics, Hardware & Tooling)
            </h3>
            <div className="stagger-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '0.85rem' }}>
              {report.additional_resources.map((item) => (
                <div
                  key={item.name}
                  className="card-interactive"
                  style={{
                    background: 'var(--bg-card-subtle)',
                    border: '1px solid var(--border-light)',
                    borderRadius: 'var(--radius-md)',
                    padding: '0.9rem 1rem',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem', marginBottom: '0.35rem' }}>
                    <strong style={{ fontSize: '0.9rem', color: 'var(--text-main)' }}>{item.name}</strong>
                    <span className="badge badge-reasoning" style={{ fontSize: '0.68rem' }}>
                      {item.priority}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--accent-blue)', marginBottom: '0.25rem' }}>
                    {item.category}
                  </div>
                  <p style={{ fontSize: '0.82rem', color: 'var(--text-body)', lineHeight: 1.45 }}>{item.purpose}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Missing Gaps */}
          {report.missing_gaps.length > 0 && (
            <div
              style={{
                background: '#fffbeb',
                border: '1px solid #fde68a',
                borderRadius: 'var(--radius-md)',
                padding: '0.9rem 1.1rem',
                marginBottom: '1.5rem',
                fontSize: '0.85rem',
                color: '#92400e',
              }}
            >
              <strong style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.35rem' }}>
                <AlertTriangle size={16} /> Remaining Resource Gaps Identified
              </strong>
              <ul style={{ marginLeft: '1.25rem', lineHeight: 1.55 }}>
                {report.missing_gaps.map((g, i) => (
                  <li key={i}>{g}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Ask User to Provide Resources */}
          <div
            style={{
              background: 'var(--bg-card-subtle)',
              border: '1px solid var(--border-light)',
              borderRadius: 'var(--radius-md)',
              padding: '1.25rem',
              marginBottom: '1.5rem',
            }}
          >
            <h3 style={{ fontSize: '1.08rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.35rem' }}>
              {report.prompt_question}
            </h3>
            <p style={{ fontSize: '0.83rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
              Submit PDF papers, CSV/JSON/Excel datasets, official dataset URLs, GitHub repositories, or technical
              documentation. Each submission is validated first and only indexed after you click Approve.
            </p>

            <form onSubmit={handleValidate}>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '0.75rem', marginBottom: '0.75rem' }}>
                <div>
                  <label htmlFor="res-type" style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, marginBottom: '0.25rem' }}>
                    Resource Type
                  </label>
                  <select
                    id="res-type"
                    value={resourceType}
                    onChange={(e) => setResourceType(e.target.value as ResourceType)}
                    className="form-control"
                    style={{ width: '100%' }}
                  >
                    <option value="paper">Research Paper (IEEE / Peer-Reviewed)</option>
                    <option value="dataset">Dataset (CSV / JSON / Excel / URL)</option>
                    <option value="algorithm">Algorithm / Model</option>
                    <option value="technology">Technology / Framework</option>
                    <option value="repository">GitHub Repository</option>
                    <option value="documentation">Technical Documentation</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="res-title" style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, marginBottom: '0.25rem' }}>
                    Title / Name *
                  </label>
                  <input
                    id="res-title"
                    type="text"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="e.g., UCI Heart Disease Dataset"
                    className="form-control"
                    style={{ width: '100%' }}
                  />
                </div>

                <div>
                  <label htmlFor="res-url" style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, marginBottom: '0.25rem' }}>
                    Official URL
                  </label>
                  <input
                    id="res-url"
                    type="url"
                    value={url}
                    onChange={(e) => setUrl(e.target.value)}
                    placeholder="https://archive.ics.uci.edu/..."
                    className="form-control"
                    style={{ width: '100%' }}
                  />
                </div>

                <div>
                  <label htmlFor="res-license" style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, marginBottom: '0.25rem' }}>
                    License (if known)
                  </label>
                  <input
                    id="res-license"
                    type="text"
                    value={license}
                    onChange={(e) => setLicense(e.target.value)}
                    placeholder="e.g., CC BY 4.0, MIT, Apache 2.0"
                    className="form-control"
                    style={{ width: '100%' }}
                  />
                </div>
              </div>

              {resourceType === 'paper' && (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '0.75rem', marginBottom: '0.75rem' }}>
                  <input
                    type="text"
                    value={authors}
                    onChange={(e) => setAuthors(e.target.value)}
                    placeholder="Authors"
                    className="form-control"
                  />
                  <input
                    type="text"
                    value={year}
                    onChange={(e) => setYear(e.target.value)}
                    placeholder="Publication year (e.g., 2025)"
                    className="form-control"
                  />
                  <input
                    type="text"
                    value={doi}
                    onChange={(e) => setDoi(e.target.value)}
                    placeholder="DOI (optional)"
                    className="form-control"
                  />
                </div>
              )}

              <textarea
                rows={2}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Brief description of relevance to your project..."
                className="form-control"
                style={{ width: '100%', marginBottom: '0.75rem' }}
              />

              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem', alignItems: 'center', justifyContent: 'space-between' }}>
                <label
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '0.45rem',
                    fontSize: '0.82rem',
                    fontWeight: 600,
                    color: 'var(--accent-blue)',
                    cursor: 'pointer',
                  }}
                >
                  <FileUp size={16} />
                  <span>Attach File Metadata (.pdf, .csv, .json, .xlsx, .xls)</span>
                  <input
                    type="file"
                    accept=".pdf,.csv,.json,.xlsx,.xls"
                    onChange={handleFileChange}
                    style={{ display: 'none' }}
                  />
                </label>

                <button type="submit" className="btn btn-primary" disabled={isValidating}>
                  <PlusCircle size={16} />
                  <span>{isValidating ? 'Validating...' : 'Validate Resource'}</span>
                </button>
              </div>

              {fileNote && (
                <div style={{ marginTop: '0.5rem', fontSize: '0.8rem', color: 'var(--accent-teal)' }}>{fileNote}</div>
              )}
              {formError && (
                <div style={{ marginTop: '0.5rem', fontSize: '0.82rem', color: '#b91c1c' }}>{formError}</div>
              )}
            </form>
          </div>

          {/* Validation & Explicit Approval Queue */}
          {reviewQueue.length > 0 && (
            <div style={{ marginBottom: '1.5rem' }}>
              <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.75rem' }}>
                Validation & Explicit Approval Queue
              </h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
                {reviewQueue.map((item) => {
                  const v = item.validation
                  const safeUrl = safeHttpUrl(v.normalized.url)
                  return (
                    <div
                      key={item.id}
                      className="card-interactive"
                      style={{
                        border: '1px solid var(--border-light)',
                        borderRadius: 'var(--radius-md)',
                        padding: '1rem',
                        background: item.status === 'dismissed' ? '#f8fafc' : '#ffffff',
                        opacity: item.status === 'dismissed' ? 0.65 : 1,
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.75rem', flexWrap: 'wrap', marginBottom: '0.5rem' }}>
                        <div>
                          <div style={{ fontWeight: 700, color: 'var(--text-main)' }}>{v.normalized.title}</div>
                          <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                            Type: {v.normalized.resource_type} • Destination: <code>{v.normalized.collection}</code> • Format: {v.normalized.format}
                            {safeUrl && (
                              <>
                                {' '}
                                •{' '}
                                <a href={safeUrl} target="_blank" rel="noopener noreferrer" style={{ color: 'var(--accent-blue)' }}>
                                  Source <ExternalLink size={11} style={{ display: 'inline' }} />
                                </a>
                              </>
                            )}
                          </div>
                        </div>
                        <span
                          className={`badge ${
                            item.status === 'approved' || v.validation_status === 'verified_ready'
                              ? 'badge-kb'
                              : v.validation_status === 'duplicate' || v.validation_status === 'rejected'
                                ? 'badge-error'
                                : 'badge-reasoning'
                          }`}
                        >
                          {item.status === 'approved'
                            ? item.retrievalVerified
                              ? 'Approved & Indexed'
                              : 'Approved & Stored'
                            : item.status === 'dismissed'
                              ? 'Dismissed'
                              : v.validation_status === 'duplicate'
                                ? 'Duplicate Detected'
                                : v.validation_status === 'rejected'
                                  ? 'Rejected'
                                  : v.validation_status === 'needs_review'
                                    ? 'Needs Review'
                                    : 'Ready for Approval'}
                        </span>
                      </div>

                      <div style={{ fontSize: '0.8rem', color: 'var(--text-body)', marginBottom: '0.5rem' }}>
                        {v.checks.map((c, idx) => (
                          <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.2rem' }}>
                            {c.status === 'pass' ? (
                              <CheckCircle2 size={13} color="var(--accent-teal)" />
                            ) : c.status === 'fail' ? (
                              <XCircle size={13} color="#dc2626" />
                            ) : (
                              <AlertTriangle size={13} color="#d97706" />
                            )}
                            <span>
                              <strong>{c.check}:</strong> {c.detail}
                            </span>
                          </div>
                        ))}
                      </div>

                      <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '0.6rem' }}>
                        {v.licensing_note}
                      </div>

                      {item.error && (
                        <div style={{ fontSize: '0.8rem', color: '#b91c1c', marginBottom: '0.5rem' }}>{item.error}</div>
                      )}

                      {item.status === 'pending' && (
                        <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
                          <button
                            type="button"
                            className="btn btn-primary"
                            disabled={!v.can_approve || approvingId === item.id}
                            onClick={() => handleApprove(item)}
                            style={{ padding: '0.35rem 0.85rem', fontSize: '0.82rem' }}
                          >
                            <ShieldCheck size={14} />
                            <span>
                              {approvingId === item.id ? 'Indexing...' : 'Approve & Add to Knowledge Base'}
                            </span>
                          </button>
                          <button
                            type="button"
                            className="btn btn-secondary"
                            onClick={() => handleDismiss(item.id)}
                            style={{ padding: '0.35rem 0.85rem', fontSize: '0.82rem' }}
                          >
                            Dismiss
                          </button>
                        </div>
                      )}
                    </div>
                  )
                })}
              </div>
            </div>
          )}

          {/* Final Resource Report */}
          <div
            style={{
              background: '#f8fafc',
              border: '1px solid var(--border-light)',
              borderRadius: 'var(--radius-md)',
              padding: '1rem 1.15rem',
            }}
          >
            <h3 style={{ fontSize: '0.98rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.75rem' }}>
              Final Resource Report
            </h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(135px, 1fr))', gap: '0.75rem', fontSize: '0.82rem' }}>
              <div><strong>{totalRecommended}</strong><div style={{ color: 'var(--text-muted)' }}>Recommended</div></div>
              <div><strong>{providedCount}</strong><div style={{ color: 'var(--text-muted)' }}>Provided by you</div></div>
              <div><strong>{verifiedCount}</strong><div style={{ color: 'var(--text-muted)' }}>Verified</div></div>
              <div><strong>{duplicateCount}</strong><div style={{ color: 'var(--text-muted)' }}>Duplicates</div></div>
              <div><strong>{sessionApprovedCount}</strong><div style={{ color: 'var(--text-muted)' }}>Approved this session</div></div>
              <div><strong>{approvedRecords.length}</strong><div style={{ color: 'var(--text-muted)' }}>Total approved indexed</div></div>
              <div><strong>{report.missing_gaps.length}</strong><div style={{ color: 'var(--text-muted)' }}>Remaining gaps</div></div>
            </div>
          </div>
        </>
      ) : (
        <div className="empty-state">
          <p>Resource requirement analysis could not be loaded. Please retry project analysis.</p>
        </div>
      )}
    </section>
  )
}
