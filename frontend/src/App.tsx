// frontend/src/App.tsx
import React, { useState } from 'react'
import { Header } from './components/Header'
import { ProjectInput } from './components/ProjectInput'
import { AnalysisProgress } from './components/AnalysisProgress'
import { Navbar } from './components/Navbar'
import { ProjectOverview } from './components/ProjectOverview'
import { ResearchPapers } from './components/ResearchPapers'
import { Datasets } from './components/Datasets'
import { Algorithms } from './components/Algorithms'
import { Technologies } from './components/Technologies'
import { ComplexityCard } from './components/ComplexityCard'
import { RoadmapTimeline } from './components/RoadmapTimeline'
import { ValidationStrategy } from './components/ValidationStrategy'
import { RisksSection } from './components/RisksSection'
import { TraceabilitySection } from './components/TraceabilitySection'
import { ReportDownloads } from './components/ReportDownloads'
import { api, normalizeErrorMessage } from './services/api'
import type { ProjectAnalysisData } from './types'
import { AlertCircle, RefreshCw } from 'lucide-react'

export const App: React.FC = () => {
  const [isAnalyzing, setIsAnalyzing] = useState<boolean>(false)
  const [analysisResult, setAnalysisResult] = useState<ProjectAnalysisData | null>(null)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [lastPayload, setLastPayload] = useState<{ title?: string; description: string; domain?: string } | null>(null)

  const handleAnalyze = async (payload: { title?: string; description: string; domain?: string }) => {
    setIsAnalyzing(true)
    setErrorMessage(null)
    setLastPayload(payload)

    try {
      const data = await api.analyzeProject(payload)
      setAnalysisResult(data)
    } catch (err: any) {
      setErrorMessage(normalizeErrorMessage(err))
    } finally {
      setIsAnalyzing(false)
    }
  }

  const handleRetry = () => {
    if (lastPayload) {
      handleAnalyze(lastPayload)
    }
  }

  return (
    <div className="app-root">
      <Header />

      <main className="container" style={{ minHeight: '80vh', paddingBottom: '4rem' }}>
        {/* Project Input Form */}
        <ProjectInput onAnalyze={handleAnalyze} isAnalyzing={isAnalyzing} />

        {/* Error Alert with Retry */}
        {errorMessage && (
          <div className="alert-box alert-error" role="alert">
            <AlertCircle size={22} style={{ flexShrink: 0, marginTop: '2px' }} />
            <div style={{ flex: 1 }}>
              <div className="alert-title">Analysis Request Error</div>
              <p style={{ fontSize: '0.9rem', marginBottom: '0.75rem' }}>{errorMessage}</p>
              {lastPayload && (
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={handleRetry}
                  disabled={isAnalyzing}
                  style={{ padding: '0.4rem 0.85rem', fontSize: '0.8rem' }}
                >
                  <RefreshCw size={14} /> Retry Analysis
                </button>
              )}
            </div>
          </div>
        )}

        {/* Multi-Stage Visual Loading Progress */}
        {isAnalyzing && <AnalysisProgress />}

        {/* Results Dashboard */}
        {analysisResult && (
          <>
            <Navbar />

            <div style={{ marginTop: '2rem' }}>
              <ProjectOverview data={analysisResult} />
              <ResearchPapers
                papers={analysisResult.papers}
                retrievalMode={analysisResult.paper_retrieval_mode}
              />
              <Datasets datasets={analysisResult.datasets} />
              <Algorithms algorithms={analysisResult.algorithms} />
              <Technologies technologies={analysisResult.technologies} />
              <ComplexityCard complexity={analysisResult.complexity} />
              <RoadmapTimeline roadmap={analysisResult.roadmap} />
              <ValidationStrategy
                strategy={
                  analysisResult.validation_strategy ||
                  (Array.isArray(analysisResult.roadmap)
                    ? undefined
                    : analysisResult.roadmap?.validation_strategy)
                }
              />
              <RisksSection
                risks={
                  analysisResult.risks ||
                  (Array.isArray(analysisResult.roadmap)
                    ? undefined
                    : analysisResult.roadmap?.risks)
                }
              />
              <TraceabilitySection data={analysisResult} />
              <ReportDownloads data={analysisResult} />
            </div>
          </>
        )}
      </main>

      <footer style={{ background: '#0f172a', color: '#94a3b8', padding: '2.5rem 0', textAlign: 'center', borderTop: '1px solid #1e293b', fontSize: '0.85rem' }}>
        <div className="container">
          <p style={{ fontWeight: 600, color: '#ffffff', marginBottom: '0.25rem' }}>
            AI Innovation Mentor • Grounded Research & Architecture System
          </p>
          <p>
            Powered by Gemini LLM • ChromaDB Vector Retrieval • Deterministic Report & Presentation Generators
          </p>
        </div>
      </footer>
    </div>
  )
}

export default App
