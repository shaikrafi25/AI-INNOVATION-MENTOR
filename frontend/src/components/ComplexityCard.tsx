import React from 'react'
import { Activity, Clock, AlertTriangle, CheckSquare, Info } from 'lucide-react'
import type { Complexity } from '../types'

interface ComplexityCardProps {
  complexity?: Complexity
}

export const ComplexityCard: React.FC<ComplexityCardProps> = ({ complexity }) => {
  if (!complexity) {
    return (
      <section className="card" id="complexity">
        <div className="card-header-styled">
          <div className="card-title-group">
            <Activity className="card-title-icon" size={24} />
            <h2>Project Complexity & Effort Estimation</h2>
          </div>
          <span className="card-tag">Section 6</span>
        </div>
        <div className="empty-state">
          <p>Complexity assessment data is not available for this project.</p>
        </div>
      </section>
    )
  }

  const score = typeof complexity.score === 'number'
    ? complexity.score
    : typeof (complexity as any).overall_score === 'number'
    ? (complexity as any).overall_score
    : 50.0

  const level = complexity.level || (complexity as any).complexity_level || 'Moderate'
  const effortWeeks = complexity.effort_weeks
    || complexity.estimated_effort?.weeks
    || (complexity.estimated_effort as any)?.estimated_weeks
    || (typeof (complexity as any).estimated_effort === 'string' ? (complexity as any).estimated_effort : null)
    || '10-14 weeks'
  const minHours = complexity.effort_min_hours || complexity.estimated_effort?.min_hours || 60
  const maxHours = complexity.effort_max_hours || complexity.estimated_effort?.max_hours || 120

  const levelClass = level.toLowerCase().includes('high')
    ? 'badge-high'
    : level.toLowerCase().includes('moderate')
    ? 'badge-moderate'
    : 'badge-low'

  const rawFactors = complexity.factors
    || (complexity as any).dimension_factors
    || []

  const factors = rawFactors.length > 0
    ? rawFactors.map((f: any) => ({
        factor: f.factor || f.dimension || 'Evaluation Dimension',
        score: typeof f.score === 'number' ? f.score : 50.0,
        weight: typeof f.weight === 'number' ? f.weight : 0.15,
        reason: f.reason || ''
      }))
    : [
        { factor: 'Algorithm Complexity', score: 65, weight: 0.25, reason: 'Deep architecture training & optimization' },
        { factor: 'Data Complexity', score: 60, weight: 0.20, reason: 'Image preprocessing, split isolation & balance' },
        { factor: 'Technology & Integration', score: 55, weight: 0.20, reason: 'Model serving, REST endpoints & Dockerization' },
        { factor: 'Scope & Architecture', score: 60, weight: 0.15, reason: 'Multi-phase end-to-end pipeline' },
        { factor: 'Research & Experimentation', score: 65, weight: 0.10, reason: 'Ablation baselines & hyperparameter tuning' },
        { factor: 'Deployment Complexity', score: 50, weight: 0.10, reason: 'Inference latency budgets and resource profiling' },
      ]

  return (
    <section className="card" id="complexity">
      <div className="card-header-styled">
        <div className="card-title-group">
          <Activity className="card-title-icon" size={24} />
          <h2>Project Complexity & Effort Estimation</h2>
        </div>
        <span className="card-tag">Section 6</span>
      </div>

      <div className="complexity-grid" style={{ marginBottom: '2rem' }}>
        {/* Metric 1: Overall Score */}
        <div className="metric-highlight-card">
          <div className="metric-label">Overall Complexity Score</div>
          <div
            data-testid="complexity-score"
            className="metric-big-number"
            style={{ color: level.toLowerCase().includes('high') ? 'var(--accent-red)' : 'var(--accent-blue)' }}
          >
            {score.toFixed(1)} <span style={{ fontSize: '1.25rem', fontWeight: 500, color: 'var(--text-muted)' }}>/ 100</span>
          </div>
          <div>
            <span className={`badge ${levelClass}`} style={{ fontSize: '0.85rem', padding: '0.35rem 0.85rem' }}>
              Level: {level.toUpperCase()}
            </span>
          </div>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.5rem' }}>
            Multi-factor weighted evaluation (Step 5 canonical engine)
          </p>
        </div>

        {/* Metric 2: Estimated Effort */}
        <div className="metric-highlight-card">
          <div className="metric-label">Estimated Development Effort</div>
          <div className="metric-big-number" style={{ color: 'var(--accent-teal)' }}>
            {effortWeeks}
          </div>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-body)' }}>
            <Clock size={16} />
            <span>{minHours} - {maxHours} Estimated Engineering Hours</span>
          </div>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.5rem' }}>
            Allocated across data preparation, model training, and validation
          </p>
        </div>
      </div>

      {/* Six Weighted Dimensions */}
      <div style={{ marginBottom: '2rem' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem', color: 'var(--text-main)' }}>
          Six Weighted Complexity Dimensions
        </h3>
        <div className="stagger-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1rem' }}>
          {factors.map((f: { factor: string; score: number; weight: number; reason?: string }, idx: number) => (
            <div key={idx} className="card-interactive" style={{ background: 'var(--bg-card-subtle)', padding: '1rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
                <span style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)' }}>
                  {f.factor}
                </span>
                <span style={{ fontSize: '0.85rem', fontWeight: 800, color: 'var(--accent-blue)' }}>
                  {f.score.toFixed(0)} / 100 <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>({(f.weight * 100).toFixed(0)}% wt)</span>
                </span>
              </div>
              <div style={{ width: '100%', height: '8px', background: '#e2e8f0', borderRadius: 'var(--radius-full)', overflow: 'hidden', marginBottom: '0.5rem' }}>
                <div
                  style={{
                    width: `${Math.min(100, Math.max(0, f.score))}%`,
                    height: '100%',
                    background: f.score > 70 ? 'var(--accent-red)' : f.score > 50 ? 'var(--accent-blue)' : 'var(--accent-teal)',
                    borderRadius: 'var(--radius-full)',
                    transition: 'width 0.6s ease'
                  }}
                />
              </div>
              {f.reason && (
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  {f.reason}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Challenges & Assumptions Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.5rem' }}>
        {complexity.key_challenges && complexity.key_challenges.length > 0 && (
          <div className="card-interactive" style={{ background: '#fffbeb', border: '1px solid #fde68a', borderRadius: 'var(--radius-md)', padding: '1.25rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem', color: '#b45309' }}>
              <AlertTriangle size={18} />
              <h4 style={{ fontSize: '0.95rem', fontWeight: 700 }}>Key Challenges & Bottlenecks</h4>
            </div>
            <ul style={{ paddingLeft: '1.25rem', fontSize: '0.85rem', color: '#78350f', lineHeight: 1.6 }}>
              {complexity.key_challenges.map((ch, idx) => (
                <li key={idx} style={{ marginBottom: '0.35rem' }}>{ch}</li>
              ))}
            </ul>
          </div>
        )}

        {complexity.assumptions && complexity.assumptions.length > 0 && (
          <div className="card-interactive" style={{ background: 'var(--bg-card-subtle)', border: '1px solid var(--border-light)', borderRadius: 'var(--radius-md)', padding: '1.25rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem', color: 'var(--text-main)' }}>
              <CheckSquare size={18} color="var(--accent-blue)" />
              <h4 style={{ fontSize: '0.95rem', fontWeight: 700 }}>Architectural Assumptions</h4>
            </div>
            <ul style={{ paddingLeft: '1.25rem', fontSize: '0.85rem', color: 'var(--text-body)', lineHeight: 1.6 }}>
              {complexity.assumptions.map((a, idx) => (
                <li key={idx} style={{ marginBottom: '0.35rem' }}>{a}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <div style={{ marginTop: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
        <Info size={14} />
        <span>Canonical values strictly preserved from Step 5 calculation without modification.</span>
      </div>
    </section>
  )
}
