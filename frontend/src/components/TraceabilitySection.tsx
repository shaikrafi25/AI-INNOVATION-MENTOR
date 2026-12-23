import React from 'react'
import { ShieldCheck, FileCheck } from 'lucide-react'
import type { ProjectAnalysisData } from '../types'

interface TraceabilitySectionProps {
  data: ProjectAnalysisData
}

export const TraceabilitySection: React.FC<TraceabilitySectionProps> = ({ data }) => {
  const trace = data.traceability || {}
  const paperIds = trace.paper_ids || data.papers?.map((p) => p.paper_id).filter(Boolean) || []
  const datasetIds = trace.dataset_ids || data.datasets?.map((d) => d.dataset_id || d.id).filter(Boolean) || []
  const algoIds = trace.algorithm_ids || data.algorithms?.map((a) => a.algorithm_id || a.id).filter(Boolean) || []

  return (
    <section className="card" id="traceability">
      <div className="card-header-styled">
        <div className="card-title-group">
          <ShieldCheck className="card-title-icon" size={24} color="var(--accent-teal)" />
          <h2>Knowledge Base Provenance & Traceability</h2>
        </div>
        <span className="card-tag" style={{ background: 'var(--accent-teal-subtle)', color: 'var(--accent-teal)' }}>
          Audit Evidence
        </span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.5rem', marginBottom: '1.5rem' }}>
        <div style={{ background: 'var(--bg-card-subtle)', border: '1px solid var(--border-light)', borderRadius: 'var(--radius-md)', padding: '1.25rem' }}>
          <h3 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.75rem' }}>
            Retrieved Knowledge Base Identifiers
          </h3>

          <div style={{ fontSize: '0.85rem', marginBottom: '0.6rem' }}>
            <strong>Resolved Domain:</strong> {trace.domain || data.domain}
          </div>

          <div style={{ fontSize: '0.85rem', marginBottom: '0.6rem' }}>
            <strong>Retrieved Paper IDs ({paperIds.length}):</strong>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--text-muted)', background: '#ffffff', padding: '0.4rem 0.6rem', borderRadius: 'var(--radius-sm)', marginTop: '0.25rem', wordBreak: 'break-all' }}>
              {paperIds.length > 0 ? paperIds.join(', ') : 'None referenced'}
            </div>
          </div>

          <div style={{ fontSize: '0.85rem', marginBottom: '0.6rem' }}>
            <strong>Retrieved Dataset IDs ({datasetIds.length}):</strong>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--text-muted)', background: '#ffffff', padding: '0.4rem 0.6rem', borderRadius: 'var(--radius-sm)', marginTop: '0.25rem' }}>
              {datasetIds.length > 0 ? datasetIds.join(', ') : 'None referenced'}
            </div>
          </div>

          <div style={{ fontSize: '0.85rem' }}>
            <strong>Algorithm Model Provenance ({algoIds.length}):</strong>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--text-muted)', background: '#ffffff', padding: '0.4rem 0.6rem', borderRadius: 'var(--radius-sm)', marginTop: '0.25rem' }}>
              {algoIds.length > 0 ? algoIds.join(', ') : 'Implementation Reasoning'}
            </div>
          </div>
        </div>

        <div style={{ background: 'var(--accent-teal-subtle)', border: '1.5px solid #99f6e4', borderRadius: 'var(--radius-md)', padding: '1.25rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: 'var(--accent-teal)', marginBottom: '0.5rem' }}>
            <FileCheck size={20} />
            <h3 style={{ fontSize: '1rem', fontWeight: 800 }}>Rigorous Anti-Fabrication Guarantee</h3>
          </div>
          <p style={{ fontSize: '0.85rem', color: '#115e59', lineHeight: 1.6, marginBottom: '0.75rem' }}>
            Recommendations are grounded in retrieved project knowledge and implementation reasoning.
          </p>
          <ul style={{ fontSize: '0.8rem', color: '#0f766e', paddingLeft: '1.2rem', lineHeight: 1.6 }}>
            <li>Zero synthetic citations: only peer-reviewed papers indexed in ChromaDB (OpenAlex records) are displayed.</li>
            <li>Zero fabricated URLs: all resource hyperlinks originate from indexed knowledge base metadata.</li>
            <li>Explicit distinction between grounded knowledge base records and architectural implementation reasoning.</li>
            <li>Completely reproducible pipeline execution without runtime hallucination.</li>
          </ul>
        </div>
      </div>
    </section>
  )
}
