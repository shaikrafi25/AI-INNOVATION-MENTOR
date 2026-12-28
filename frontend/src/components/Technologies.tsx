import React from 'react'
import { Layers, ShieldCheck } from 'lucide-react'
import type { Technology } from '../types'

interface TechnologiesProps {
  technologies: Technology[]
}

export const Technologies: React.FC<TechnologiesProps> = ({ technologies }) => {
  return (
    <section className="card" id="technologies">
      <div className="card-header-styled">
        <div className="card-title-group">
          <Layers className="card-title-icon" size={24} />
          <h2>Recommended Technology Stack</h2>
        </div>
        <span className="card-tag">Section 5</span>
      </div>

      {!technologies || technologies.length === 0 ? (
        <div className="empty-state">
          <Layers className="empty-state-icon" size={40} />
          <p style={{ fontWeight: 600 }}>No technology recommendations were returned.</p>
        </div>
      ) : (
        <div className="stagger-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.25rem' }}>
          {technologies.map((tech, idx) => {
            const isKB = tech.source === 'knowledge_base'

            return (
              <div
                key={idx}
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
                    <h3 style={{ fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)' }}>
                      {tech.name}
                    </h3>
                    <span className={`badge ${isKB ? 'badge-kb' : 'badge-reasoning'}`}>
                      {isKB ? 'Knowledge Base' : 'Implementation Reasoning'}
                    </span>
                  </div>

                  {tech.category && (
                    <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--accent-blue)', marginBottom: '0.5rem' }}>
                      {tech.category}
                    </div>
                  )}

                  {tech.purpose && (
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-body)', marginBottom: '0.4rem' }}>
                      <strong>Purpose:</strong> {tech.purpose}
                    </div>
                  )}

                  {tech.reason && (
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-body)', marginBottom: '0.4rem' }}>
                      <strong>Selection Rationale:</strong> {tech.reason}
                    </div>
                  )}

                  {tech.relationship_to_algorithm && (
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', background: '#ffffff', padding: '0.5rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)', marginTop: '0.5rem' }}>
                      <strong>Algorithmic Tie:</strong> {tech.relationship_to_algorithm}
                    </div>
                  )}
                </div>

                <div style={{ marginTop: '0.75rem', paddingTop: '0.5rem', borderTop: '1px solid var(--border-light)', fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                  <ShieldCheck size={14} color={isKB ? 'var(--accent-teal)' : 'var(--accent-blue)'} />
                  <span>{isKB ? 'Retrieved from technology catalog' : 'Selected based on architecture best practices'}</span>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </section>
  )
}
