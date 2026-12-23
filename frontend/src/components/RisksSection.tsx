import React from 'react'
import { AlertTriangle, ShieldCheck } from 'lucide-react'
import type { Risk } from '../types'

interface RisksSectionProps {
  risks?: Risk[]
}

export const RisksSection: React.FC<RisksSectionProps> = ({ risks }) => {
  const displayRisks = risks && risks.length > 0 ? risks : [
    {
      risk: 'Dataset imbalance or limited coverage across target classes or domains.',
      phase: 'Phase 2',
      mitigation: 'Apply stratified sampling, class weighting, and targeted preprocessing/augmentation.'
    },
    {
      risk: 'Model overfitting to training artifacts rather than generalizable patterns.',
      phase: 'Phase 3',
      mitigation: 'Use regularization, early stopping, and strictly isolated validation/test splits.'
    },
    {
      risk: 'Inference latency exceeding operational budgets under target workloads.',
      phase: 'Phase 5',
      mitigation: 'Profile bottlenecks and apply batching, caching, or model optimization/quantization.'
    }
  ]

  return (
    <section className="card" id="risks">
      <div className="card-header-styled">
        <div className="card-title-group">
          <AlertTriangle className="card-title-icon" size={24} color="#d97706" />
          <h2>Technical Risks & Mitigations</h2>
        </div>
        <span className="card-tag">Section 9</span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {displayRisks.map((item, idx) => (
          <div
            key={idx}
            style={{
              background: '#ffffff',
              border: '1px solid var(--border-light)',
              borderRadius: 'var(--radius-md)',
              padding: '1.25rem',
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
              gap: '1rem',
              alignItems: 'center'
            }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.35rem' }}>
                <span style={{ fontSize: '0.75rem', fontWeight: 800, color: '#b45309', background: '#fef3c7', padding: '0.2rem 0.5rem', borderRadius: 'var(--radius-sm)' }}>
                  {item.phase || 'General'}
                </span>
                <span style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)' }}>
                  Identified Risk
                </span>
              </div>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-body)', lineHeight: 1.5 }}>
                {item.risk}
              </p>
            </div>

            <div style={{ background: 'var(--bg-card-subtle)', padding: '0.85rem', borderRadius: 'var(--radius-sm)', borderLeft: '3px solid var(--accent-teal)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', marginBottom: '0.25rem', color: 'var(--accent-teal)', fontSize: '0.8rem', fontWeight: 700 }}>
                <ShieldCheck size={15} />
                <span>Architectural Mitigation</span>
              </div>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-body)', lineHeight: 1.5 }}>
                {item.mitigation}
              </p>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
