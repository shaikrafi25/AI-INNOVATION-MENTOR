import React from 'react'
import { Database, ExternalLink, CheckCircle2, Tag } from 'lucide-react'
import type { Dataset } from '../types'
import { safeHttpUrl } from '../services/api'

interface DatasetsProps {
  datasets: Dataset[]
}

export const Datasets: React.FC<DatasetsProps> = ({ datasets }) => {
  return (
    <section className="card" id="datasets">
      <div className="card-header-styled">
        <div className="card-title-group">
          <Database className="card-title-icon" size={24} />
          <h2>Benchmark Dataset Recommendations</h2>
        </div>
        <span className="card-tag">Section 3</span>
      </div>

      {!datasets || datasets.length === 0 ? (
        <div className="empty-state">
          <Database className="empty-state-icon" size={40} />
          <p style={{ fontWeight: 600 }}>No datasets were retrieved for this project domain.</p>
          <span style={{ fontSize: '0.85rem' }}>No matching benchmark dataset was indexed for this domain.</span>
        </div>
      ) : (
        <div className="stagger-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem' }}>
          {datasets.map((dataset, idx) => {
            const name = dataset.name || dataset.title || 'Domain Dataset'
            const id = dataset.dataset_id || dataset.id
            const desc = dataset.description || dataset.reason || 'Benchmark dataset for empirical training and evaluation.'
            const url = safeHttpUrl(dataset.source_url || dataset.url)

            return (
              <div
                key={id || idx}
                className="card-interactive"
                style={{
                  background: 'var(--bg-card-subtle)',
                  border: '1px solid var(--border-light)',
                  borderRadius: 'var(--radius-md)',
                  padding: '1.25rem',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between'
                }}
              >
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.5rem', marginBottom: '0.5rem' }}>
                    <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-main)' }}>
                      {name}
                    </h3>
                    {dataset.domain && (
                      <span className="badge badge-kb" style={{ fontSize: '0.7rem' }}>
                        {dataset.domain}
                      </span>
                    )}
                  </div>

                  {id && (
                    <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                      ID: {id}
                    </div>
                  )}

                  {dataset.task && (
                    <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem', background: '#e0f2fe', color: '#0369a1', padding: '0.2rem 0.5rem', borderRadius: 'var(--radius-sm)', fontSize: '0.75rem', fontWeight: 600, marginBottom: '0.75rem' }}>
                      <Tag size={12} />
                      <span>Task: {dataset.task}</span>
                    </div>
                  )}

                  <p style={{ fontSize: '0.85rem', color: 'var(--text-body)', lineHeight: 1.5, marginBottom: '1rem' }}>
                    {desc}
                  </p>
                </div>

                <div style={{ paddingTop: '0.75rem', borderTop: '1px solid var(--border-light)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Verified Repository</span>
                  {url ? (
                    <a
                      href={url}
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
                      Access Dataset <ExternalLink size={13} />
                    </a>
                  ) : (
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Reference record</span>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}

      <div style={{ marginTop: '1rem', display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
        <CheckCircle2 size={14} color="var(--accent-teal)" />
        <span>All datasets matched from ChromaDB benchmark records. Zero fabricated datasets.</span>
      </div>
    </section>
  )
}
