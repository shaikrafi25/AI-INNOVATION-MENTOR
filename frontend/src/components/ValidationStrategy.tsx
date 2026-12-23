// frontend/src/components/ValidationStrategy.tsx
import React from 'react'
import { ShieldCheck, CheckCircle2 } from 'lucide-react'

interface ValidationStrategyProps {
  strategy?: string[]
}

export const ValidationStrategy: React.FC<ValidationStrategyProps> = ({ strategy }) => {
  const steps = strategy && strategy.length > 0 ? strategy : [
    'Dataset split isolation: ensure held-out validation and test sets have zero train-data leakage.',
    'Model baseline convergence: verify loss, precision, recall, and F1 curve stability across training epochs.',
    'API contract and latency testing: test FastAPI endpoint inference times and schema validation against malformed payloads.',
    'End-to-end user scenario validation: verify end-to-end inference from raw input query to final prediction.'
  ]

  return (
    <section className="card" id="validation">
      <div className="card-header-styled">
        <div className="card-title-group">
          <ShieldCheck className="card-title-icon" size={24} />
          <h2>Quality Assurance & Validation Protocol</h2>
        </div>
        <span className="card-tag">Section 8</span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.25rem' }}>
        {steps.map((item, idx) => (
          <div
            key={idx}
            style={{
              background: 'var(--bg-card-subtle)',
              border: '1px solid var(--border-light)',
              borderRadius: 'var(--radius-md)',
              padding: '1.25rem',
              display: 'flex',
              alignItems: 'flex-start',
              gap: '0.75rem'
            }}
          >
            <div style={{ background: '#dcfce7', padding: '0.35rem', borderRadius: '50%', color: '#15803d', marginTop: '0.1rem' }}>
              <CheckCircle2 size={16} />
            </div>
            <div>
              <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.25rem' }}>
                Protocol Check #{idx + 1}
              </div>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-body)', lineHeight: 1.5 }}>
                {item}
              </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
