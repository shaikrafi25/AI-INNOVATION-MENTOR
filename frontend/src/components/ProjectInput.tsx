// frontend/src/components/ProjectInput.tsx
import React, { useState } from 'react'
import { Sparkles, Trash2, ArrowRight } from 'lucide-react'

interface ProjectInputProps {
  onAnalyze: (payload: { title?: string; description: string; domain?: string }) => void
  isAnalyzing: boolean
}

export const ProjectInput: React.FC<ProjectInputProps> = ({ onAnalyze, isAnalyzing }) => {
  const [description, setDescription] = useState<string>('')
  const [title, setTitle] = useState<string>('')
  const [domain, setDomain] = useState<string>('')

  const exampleSeeds = [
    {
      label: 'Plant Leaf Disease Detection',
      text: 'Build a computer vision system to detect plant diseases from leaf images.',
      dom: 'Computer Vision'
    },
    {
      label: 'Medical MRI Tumor Segmentation',
      text: 'Develop a Vision Transformer architecture for automatic brain tumor segmentation in multi-modal MRI scans.',
      dom: 'Healthcare / Medical AI'
    },
    {
      label: 'Cybersecurity Network Intrusion',
      text: 'Implement an explainable anomaly detection model to identify zero-day attacks and DDoS intrusions in network packet logs.',
      dom: 'Cybersecurity'
    }
  ]

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!description.trim() || isAnalyzing) return

    onAnalyze({
      title: title.trim() || undefined,
      description: description.trim(),
      domain: domain.trim() || undefined
    })
  }

  const handleClear = () => {
    setDescription('')
    setTitle('')
    setDomain('')
  }

  const handleApplySeed = (seed: { text: string; label: string; dom: string }) => {
    setDescription(seed.text)
    setTitle(seed.label)
    setDomain(seed.dom)
  }

  return (
    <section className="input-section" id="project-input">
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="input-label" htmlFor="project-description">
            Describe your project idea or problem statement: <span style={{ color: 'var(--accent-red)' }}>*</span>
          </label>
          <textarea
            id="project-description"
            className="form-control"
            rows={4}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Build a computer vision system to detect plant diseases from leaf images."
            disabled={isAnalyzing}
            required
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '1rem', marginBottom: '1rem' }}>
          <div>
            <label className="input-label" htmlFor="project-title" style={{ fontSize: '0.85rem' }}>
              Project Title (Optional - auto-derived if blank):
            </label>
            <input
              id="project-title"
              type="text"
              className="form-control"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Plant Leaf Disease Diagnostic AI"
              disabled={isAnalyzing}
            />
          </div>

          <div>
            <label className="input-label" htmlFor="project-domain" style={{ fontSize: '0.85rem' }}>
              Target Domain (Optional - auto-detected):
            </label>
            <select
              id="project-domain"
              className="form-control"
              value={domain}
              onChange={(e) => setDomain(e.target.value)}
              disabled={isAnalyzing}
            >
              <option value="">Auto-Detect via Semantic Classifier</option>
              <option value="Computer Vision">Computer Vision</option>
              <option value="Natural Language Processing">Natural Language Processing</option>
              <option value="LLM / RAG">LLM / RAG</option>
              <option value="Healthcare / Medical AI">Healthcare / Medical AI</option>
              <option value="Agriculture">Agriculture</option>
              <option value="Cybersecurity">Cybersecurity</option>
              <option value="Generative AI">Generative AI</option>
              <option value="Time Series">Time Series</option>
              <option value="Recommendation Systems">Recommendation Systems</option>
              <option value="Machine Learning">Machine Learning</option>
            </select>
          </div>
        </div>

        <div style={{ marginTop: '0.75rem' }}>
          <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-muted)' }}>
            Quick Examples:
          </span>
          <div className="quick-seeds">
            {exampleSeeds.map((seed, idx) => (
              <button
                key={idx}
                type="button"
                className="seed-chip"
                onClick={() => handleApplySeed(seed)}
                disabled={isAnalyzing}
              >
                {seed.label}
              </button>
            ))}
          </div>
        </div>

        <div className="button-group">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={!description.trim() || isAnalyzing}
          >
            {isAnalyzing ? (
              <>
                <Sparkles size={18} className="animate-spin" />
                Analyzing Project Pipeline...
              </>
            ) : (
              <>
                <Sparkles size={18} />
                Analyze Project
                <ArrowRight size={16} />
              </>
            )}
          </button>

          <button
            type="button"
            className="btn btn-secondary"
            onClick={handleClear}
            disabled={isAnalyzing || (!description && !title && !domain)}
          >
            <Trash2 size={16} />
            Clear
          </button>
        </div>
      </form>
    </section>
  )
}
