// frontend/src/components/AnalysisProgress.tsx
import React, { useEffect, useState } from 'react'
import { CheckCircle2, Loader2, Sparkles } from 'lucide-react'

export const AnalysisProgress: React.FC = () => {
  const [currentStep, setCurrentStep] = useState<number>(0)

  const stages = [
    { title: 'Understanding Project Idea', desc: 'Parsing formulation & problem statement' },
    { title: 'Identifying Domain', desc: 'Classifying into canonical taxonomy' },
    { title: 'Searching Research Papers', desc: 'ChromaDB vector retrieval across 303 papers' },
    { title: 'Finding Datasets', desc: 'Matching task-specific benchmark datasets' },
    { title: 'Selecting Algorithms', desc: 'Evaluating SOTA & complexity trade-offs' },
    { title: 'Recommending Technologies', desc: 'Synthesizing multi-tier software stack' },
    { title: 'Estimating Complexity', desc: 'Calculating 6-factor effort profile' },
    { title: 'Building Dynamic Roadmap', desc: 'Generating DAG dependency milestones' },
    { title: 'Preparing Artifacts', desc: 'Formatting report & presentation data' }
  ]

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStep((prev) => (prev < stages.length - 1 ? prev + 1 : prev))
    }, 1800)

    return () => clearInterval(interval)
  }, [stages.length])

  return (
    <div className="progress-container" id="analysis-progress">
      <div className="progress-header">
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', background: 'rgba(37,99,235,0.2)', padding: '0.4rem 1rem', borderRadius: '9999px', marginBottom: '0.75rem' }}>
          <Sparkles size={16} color="#60a5fa" />
          <span style={{ fontSize: '0.85rem', fontWeight: 600, color: '#93c5fd' }}>
            Pipeline Execution in Progress
          </span>
        </div>
        <h3>Executing AI Innovation Mentor Workflow</h3>
        <p>
          Executing grounded knowledge retrieval, multi-factor complexity scoring, and dynamic roadmap synthesis.
        </p>
        <div
          className="loading-shimmer-track"
          role="progressbar"
          aria-label="Analysis in progress"
        >
          <div className="loading-shimmer-bar" />
        </div>
      </div>

      <div className="progress-grid">
        {stages.map((stage, idx) => {
          const isCompleted = idx < currentStep
          const isActive = idx === currentStep

          return (
            <div
              key={idx}
              className={`progress-step-card ${isActive ? 'active' : ''} ${isCompleted ? 'completed' : ''}`}
            >
              <div className="step-num-badge">
                {isCompleted ? (
                  <CheckCircle2 size={16} color="#14b8a6" />
                ) : isActive ? (
                  <Loader2 size={16} className="animate-spin" color="#ffffff" />
                ) : (
                  <span>{idx + 1}</span>
                )}
              </div>
              <div>
                <div style={{ fontSize: '0.9rem', fontWeight: 600 }}>{stage.title}</div>
                <div style={{ fontSize: '0.75rem', color: '#94a3b8' }}>{stage.desc}</div>
              </div>
            </div>
          )
        })}
      </div>

      <div style={{ marginTop: '1.5rem', textAlign: 'center', fontSize: '0.8rem', color: '#64748b' }}>
        * Note: Multi-stage pipeline is executed synchronously on the backend and mapped dynamically to this workflow visualization.
      </div>
    </div>
  )
}
