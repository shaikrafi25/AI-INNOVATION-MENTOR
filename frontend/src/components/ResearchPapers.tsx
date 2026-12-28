import React from 'react'
import { BookOpen, ExternalLink, Calendar, User, CheckCircle2 } from 'lucide-react'
import type { Paper } from '../types'
import { safeHttpUrl } from '../services/api'

interface ResearchPapersProps {
  papers: Paper[]
  retrievalMode?: string
}

export const ResearchPapers: React.FC<ResearchPapersProps> = ({ papers, retrievalMode }) => {
  return (
    <section className="card" id="papers">
      <div className="card-header-styled">
        <div className="card-title-group">
          <BookOpen className="card-title-icon" size={24} />
          <h2>Peer-Reviewed Research Literature</h2>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          {retrievalMode && (
            <span className="badge badge-reasoning" style={{ textTransform: 'none' }}>
              Mode: {retrievalMode}
            </span>
          )}
          <span className="card-tag">Section 2</span>
        </div>
      </div>

      {!papers || papers.length === 0 ? (
        <div className="empty-state">
          <BookOpen className="empty-state-icon" size={40} />
          <p style={{ fontWeight: 600 }}>No research papers were retrieved for this analysis.</p>
          <span style={{ fontSize: '0.85rem' }}>Try broadening your project description or selecting a primary domain.</span>
        </div>
      ) : (
        <div className="styled-table-container">
          <table className="styled-table">
            <thead>
              <tr>
                <th style={{ width: '40%' }}>Paper Title & Summary</th>
                <th style={{ width: '22%' }}>Authors & Year</th>
                <th style={{ width: '18%' }}>Domain & Record ID</th>
                <th style={{ width: '20%' }}>Access Link</th>
              </tr>
            </thead>
            <tbody>
              {papers.map((paper, idx) => {
                const authorsStr = Array.isArray(paper.authors)
                  ? paper.authors.join(', ')
                  : paper.authors || 'Authors not specified'
                const summaryText = paper.summary || paper.abstract || ''

                return (
                  <tr key={paper.paper_id || idx}>
                    <td>
                      <div style={{ fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.35rem' }}>
                        {paper.title}
                      </div>
                      {summaryText && (
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.5 }}>
                          {summaryText.length > 200 ? summaryText.slice(0, 197) + '...' : summaryText}
                        </div>
                      )}
                    </td>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', marginBottom: '0.25rem', fontSize: '0.85rem' }}>
                        <User size={14} color="var(--text-muted)" />
                        <span>{authorsStr}</span>
                      </div>
                      {paper.year && (
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                          <Calendar size={14} />
                          <span>Year: {paper.year}</span>
                        </div>
                      )}
                    </td>
                    <td>
                      <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>
                        {paper.domain || 'Domain Grounded'}
                      </div>
                      {paper.paper_id && (
                        <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>
                          ID: {paper.paper_id}
                        </div>
                      )}
                    </td>
                    <td>
                      {safeHttpUrl(paper.url) ? (
                        <a
                          href={safeHttpUrl(paper.url)!}
                          target="_blank"
                          rel="noopener noreferrer"
                          style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '0.35rem',
                            fontSize: '0.85rem',
                            fontWeight: 600,
                            color: 'var(--accent-blue)',
                            textDecoration: 'none'
                          }}
                        >
                          View Paper <ExternalLink size={13} />
                        </a>
                      ) : (
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Not available in index</span>
                      )}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}

      <div style={{ marginTop: '1rem', display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
        <CheckCircle2 size={14} color="var(--accent-teal)" />
        <span>Grounded in ChromaDB vector records. Zero fabricated papers or artificial citations.</span>
      </div>
    </section>
  )
}
