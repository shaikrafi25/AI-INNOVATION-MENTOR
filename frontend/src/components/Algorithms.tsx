import React from 'react'
import { Cpu, ShieldCheck } from 'lucide-react'
import type { Algorithm } from '../types'

interface AlgorithmsProps {
  algorithms: Algorithm[]
}

export const Algorithms: React.FC<AlgorithmsProps> = ({ algorithms }) => {
  return (
    <section className="card" id="algorithms">
      <div className="card-header-styled">
        <div className="card-title-group">
          <Cpu className="card-title-icon" size={24} />
          <h2>Recommended Algorithmic Models</h2>
        </div>
        <span className="card-tag">Section 4</span>
      </div>

      {!algorithms || algorithms.length === 0 ? (
        <div className="empty-state">
          <Cpu className="empty-state-icon" size={40} />
          <p style={{ fontWeight: 600 }}>No algorithm recommendations were returned.</p>
        </div>
      ) : (
        <div className="stagger-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem' }}>
          {algorithms.map((algo, idx) => {
            const isKB = algo.source === 'knowledge_base'
            const applicationsStr = Array.isArray(algo.applications)
              ? algo.applications.join(', ')
              : algo.applications || (Array.isArray(algo.recommended_applications) ? algo.recommended_applications.join(', ') : algo.recommended_applications) || 'General pattern recognition'
            const problemTypesStr = Array.isArray(algo.problem_types)
              ? algo.problem_types.join(', ')
              : algo.problem_types || 'Supervised Learning'

            return (
              <div
                key={algo.algorithm_id || idx}
                className="card-interactive"
                style={{
                  background: '#ffffff',
                  border: `1.5px solid ${isKB ? '#99f6e4' : '#bfdbfe'}`,
                  borderRadius: 'var(--radius-md)',
                  padding: '1.35rem',
                  boxShadow: 'var(--shadow-sm)',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between'
                }}
              >
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.5rem', marginBottom: '0.5rem' }}>
                    <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--text-main)' }}>
                      {algo.name}
                    </h3>
                    <span className={`badge ${isKB ? 'badge-kb' : 'badge-reasoning'}`}>
                      {isKB ? 'Knowledge Base' : 'Implementation Reasoning'}
                    </span>
                  </div>

                  {algo.algorithm_id && (
                    <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                      ID: {algo.algorithm_id}
                    </div>
                  )}

                  <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '0.75rem' }}>
                    {algo.category && (
                      <span style={{ fontSize: '0.75rem', background: 'var(--bg-card-subtle)', padding: '0.2rem 0.5rem', borderRadius: 'var(--radius-sm)', fontWeight: 600 }}>
                        Category: {algo.category}
                      </span>
                    )}
                    {algo.complexity && (
                      <span style={{ fontSize: '0.75rem', background: '#fef3c7', color: '#92400e', padding: '0.2rem 0.5rem', borderRadius: 'var(--radius-sm)', fontWeight: 600 }}>
                        Complexity: {algo.complexity}
                      </span>
                    )}
                  </div>

                  <div style={{ fontSize: '0.85rem', color: 'var(--text-body)', marginBottom: '0.5rem' }}>
                    <strong>Problem Fit:</strong> {problemTypesStr}
                  </div>

                  <div style={{ fontSize: '0.85rem', color: 'var(--text-body)', marginBottom: '0.5rem' }}>
                    <strong>Target Applications:</strong> {applicationsStr}
                  </div>

                  {(algo.rationale || algo.reason) && (
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', background: 'var(--bg-card-subtle)', padding: '0.75rem', borderRadius: 'var(--radius-sm)', marginTop: '0.5rem', lineHeight: 1.5 }}>
                      <em>"{algo.rationale || algo.reason}"</em>
                    </div>
                  )}
                </div>

                <div style={{ marginTop: '1rem', paddingTop: '0.5rem', borderTop: '1px solid var(--border-light)', fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                  <ShieldCheck size={14} color={isKB ? 'var(--accent-teal)' : 'var(--accent-blue)'} />
                  <span>{isKB ? 'Retrieved directly from ChromaDB algorithms index' : 'Recommended via SOTA implementation reasoning'}</span>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </section>
  )
}
