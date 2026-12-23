import React from 'react'
import { Calendar, Clock, GitBranch, Milestone } from 'lucide-react'
import type { DynamicRoadmap, Phase } from '../types'

interface RoadmapTimelineProps {
  roadmap?: DynamicRoadmap | Phase[]
}

export const RoadmapTimeline: React.FC<RoadmapTimelineProps> = ({ roadmap }) => {
  if (!roadmap) {
    return (
      <section className="card" id="roadmap">
        <div className="card-header-styled">
          <div className="card-title-group">
            <Calendar className="card-title-icon" size={24} />
            <h2>Dynamic Project Roadmap & Milestones</h2>
          </div>
          <span className="card-tag">Section 7</span>
        </div>
        <div className="empty-state">
          <p>Roadmap information is not available.</p>
        </div>
      </section>
    )
  }

  // Handle both dynamic dictionary and backward-compatible phase list
  const isDict = !Array.isArray(roadmap)
  const roadmapObj = isDict ? (roadmap as DynamicRoadmap) : {}
  const rawPhases: Phase[] = Array.isArray(roadmap) ? roadmap : roadmapObj.phases || []
  const goal = roadmapObj.project_goal || 'Project Execution and Evaluation'
  const duration = roadmapObj.total_estimated_duration || '10-14 weeks'
  const source = roadmapObj.source || 'gemini_dynamic'
  const totalMinH = roadmapObj.total_estimated_hours?.min ?? 60
  const totalMaxH = roadmapObj.total_estimated_hours?.max ?? 120

  return (
    <section className="card" id="roadmap">
      <div className="card-header-styled">
        <div className="card-title-group">
          <Calendar className="card-title-icon" size={24} />
          <h2>Dynamic Project Roadmap & Milestones</h2>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
          <span className="badge badge-kb" style={{ textTransform: 'none' }}>
            Engine: {source}
          </span>
          <span className="card-tag">Section 7</span>
        </div>
      </div>

      {/* Goal & Overview Bar */}
      <div style={{ background: 'linear-gradient(135deg, var(--bg-card-subtle) 0%, #ffffff 100%)', border: '1px solid var(--border-light)', borderRadius: 'var(--radius-md)', padding: '1.25rem', marginBottom: '2rem' }}>
        <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--accent-blue)', textTransform: 'uppercase', marginBottom: '0.25rem' }}>
          Project Goal
        </div>
        <h3 style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--text-main)', marginBottom: '0.75rem' }}>
          {goal}
        </h3>
        <div style={{ display: 'flex', gap: '1.5rem', flexWrap: 'wrap', fontSize: '0.85rem', color: 'var(--text-body)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <Clock size={15} color="var(--accent-teal)" />
            <span><strong>Total Duration:</strong> {duration}</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <Calendar size={15} color="var(--accent-blue)" />
            <span><strong>Engineering Effort:</strong> {totalMinH} - {totalMaxH} Hours</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <GitBranch size={15} color="var(--accent-purple)" />
            <span><strong>Phases:</strong> {rawPhases.length} sequential execution blocks</span>
          </div>
        </div>
      </div>

      {/* Timeline of Phases */}
      {rawPhases.length === 0 ? (
        <div className="empty-state">
          <p>No roadmap phases defined for this project.</p>
        </div>
      ) : (
        <div className="roadmap-timeline">
          {rawPhases.map((phase, idx) => {
            const phaseNum = phase.phase_number || phase.phase || idx + 1
            const phaseName = phase.name || phase.title || `Phase ${phaseNum}`
            const tasks = phase.tasks || phase.goals || []
            const deliverables = phase.deliverables || []
            const validation = phase.validation || []
            const deps = phase.dependencies || []

            return (
              <div key={phase.phase_id || idx} className="phase-item">
                <div className="phase-node" />

                <div className="phase-title-line">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
                    <span style={{ fontSize: '0.85rem', fontWeight: 800, color: 'var(--accent-blue)', background: 'var(--accent-blue-subtle)', padding: '0.2rem 0.6rem', borderRadius: 'var(--radius-sm)' }}>
                      PHASE {phaseNum}
                    </span>
                    <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--text-main)' }}>
                      {phaseName}
                    </h3>
                  </div>

                  <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--accent-teal)', background: 'var(--accent-teal-subtle)', padding: '0.25rem 0.65rem', borderRadius: 'var(--radius-full)' }}>
                    ⏱ {phase.duration}
                  </div>
                </div>

                {phase.objective && (
                  <div style={{ fontSize: '0.9rem', color: 'var(--text-body)', marginBottom: '1rem', fontStyle: 'italic' }}>
                    Focus: {phase.objective}
                  </div>
                )}

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '1rem', marginTop: '0.75rem' }}>
                  {/* Tasks */}
                  {tasks.length > 0 && (
                    <div style={{ background: 'var(--bg-card-subtle)', padding: '0.85rem', borderRadius: 'var(--radius-sm)' }}>
                      <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.4rem' }}>
                        Key Tasks:
                      </div>
                      <ul style={{ paddingLeft: '1.2rem', fontSize: '0.8rem', color: 'var(--text-body)', lineHeight: 1.5 }}>
                        {tasks.map((t, tIdx) => (
                          <li key={tIdx} style={{ marginBottom: '0.25rem' }}>{t}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Deliverables */}
                  {deliverables.length > 0 && (
                    <div style={{ background: 'var(--bg-card-subtle)', padding: '0.85rem', borderRadius: 'var(--radius-sm)' }}>
                      <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--accent-teal)', marginBottom: '0.4rem' }}>
                        Phase Deliverables:
                      </div>
                      <ul style={{ paddingLeft: '1.2rem', fontSize: '0.8rem', color: 'var(--text-body)', lineHeight: 1.5 }}>
                        {deliverables.map((d, dIdx) => (
                          <li key={dIdx} style={{ marginBottom: '0.25rem' }}>{d}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Validation & Dependencies */}
                  <div style={{ background: 'var(--bg-card-subtle)', padding: '0.85rem', borderRadius: 'var(--radius-sm)' }}>
                    {validation.length > 0 && (
                      <div style={{ marginBottom: '0.5rem' }}>
                        <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--accent-purple)', marginBottom: '0.2rem' }}>
                          Validation Gate:
                        </div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-body)' }}>
                          {validation.join('; ')}
                        </div>
                      </div>
                    )}

                    {deps.length > 0 && (
                      <div>
                        <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)' }}>
                          Dependencies:
                        </div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                          Requires: {deps.join(', ')}
                        </div>
                      </div>
                    )}

                    {phase.milestone && (
                      <div style={{ marginTop: '0.4rem', display: 'flex', alignItems: 'center', gap: '0.3rem', fontSize: '0.8rem', fontWeight: 600, color: 'var(--accent-blue)' }}>
                        <Milestone size={14} />
                        <span>Milestone: {phase.milestone}</span>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </section>
  )
}
