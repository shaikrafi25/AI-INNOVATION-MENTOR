import React from 'react'
import { Compass, Tag, FileText, Info } from 'lucide-react'
import type { ProjectAnalysisData } from '../types'

interface ProjectOverviewProps {
  data: ProjectAnalysisData
}

export const ProjectOverview: React.FC<ProjectOverviewProps> = ({ data }) => {
  const analysis = data.analysis || {}
  const domain = data.domain || analysis.domain || 'General AI'
  const detectedDomain = data.detected_domain || analysis.detected_domain
  const domainSource = data.domain_source || 'Taxonomy Classifier'

  return (
    <section className="card" id="overview">
      <div className="card-header-styled">
        <div className="card-title-group">
          <Compass className="card-title-icon" size={24} />
          <h2>Project Overview & Problem Formulation</h2>
        </div>
        <span className="card-tag">Section 1</span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.5rem', marginBottom: '1.5rem' }}>
        <div style={{ background: 'var(--bg-card-subtle)', padding: '1.25rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
            <FileText size={18} color="var(--accent-blue)" />
            <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
              Project Title
            </span>
          </div>
          <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-main)', marginBottom: '0.5rem' }}>
            {data.title}
          </h3>
          {data.project_id && (
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
              Project ID: {data.project_id}
            </div>
          )}
        </div>

        <div style={{ background: 'var(--bg-card-subtle)', padding: '1.25rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
            <Tag size={18} color="var(--accent-teal)" />
            <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
              Identified Canonical Domain
            </span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--accent-teal)' }}>
              {domain}
            </span>
            <span className="badge badge-kb">
              Verified Taxonomy
            </span>
          </div>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.4rem' }}>
            Resolution Source: {domainSource} {detectedDomain && `(Detected: ${detectedDomain})`}
          </div>
        </div>
      </div>

      <div style={{ marginBottom: '1.25rem' }}>
        <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.5rem' }}>
          Original Project Idea / Problem Statement:
        </h4>
        <p style={{ color: 'var(--text-body)', lineHeight: 1.6, background: '#ffffff', padding: '1rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
          {data.description}
        </p>
      </div>

      {analysis.project_summary && (
        <div style={{ background: 'var(--accent-blue-subtle)', border: '1px solid #bfdbfe', borderRadius: 'var(--radius-md)', padding: '1.25rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
            <Info size={18} color="var(--accent-blue)" />
            <span style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--accent-blue)', textTransform: 'uppercase' }}>
              Executive AI Advisory Summary
            </span>
          </div>
          <p style={{ color: '#1e3a8a', fontSize: '0.95rem', lineHeight: 1.6 }}>
            {analysis.project_summary}
          </p>
        </div>
      )}
    </section>
  )
}
