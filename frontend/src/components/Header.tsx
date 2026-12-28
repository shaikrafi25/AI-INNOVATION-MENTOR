import React, { useEffect, useState } from 'react'
import { Sparkles, Brain, RefreshCw } from 'lucide-react'
import { api } from '../services/api'
import type { BackendHealth } from '../types'

export const Header: React.FC = () => {
  const [health, setHealth] = useState<BackendHealth | null>(null)
  const [isChecking, setIsChecking] = useState<boolean>(true)

  const checkBackendStatus = async () => {
    setIsChecking(true)
    try {
      const data = await api.checkHealth()
      setHealth(data)
    } catch {
      setHealth(null)
    } finally {
      setIsChecking(false)
    }
  }

  useEffect(() => {
    let active = true
    const runCheck = async () => {
      setIsChecking(true)
      try {
        const data = await api.checkHealth()
        if (active) setHealth(data)
      } catch {
        if (active) setHealth(null)
      } finally {
        if (active) setIsChecking(false)
      }
    }
    runCheck()
    const timer = setInterval(runCheck, 30000)
    return () => {
      active = false
      clearInterval(timer)
    }
  }, [])

  return (
    <header className="app-header">
      <div className="container">
        <div className="header-top">
          <div className="brand-wrapper">
            <div className="brand-icon">
              <Brain size={28} color="#ffffff" />
            </div>
            <div>
              <div className="brand-title">AI Innovation Mentor</div>
              <div className="brand-subtitle">Grounded Research & Engineering Advisory</div>
            </div>
          </div>

          <div className="header-badge-group">
            <div className="status-badge">
              <span className={`status-indicator ${health ? 'healthy' : 'connecting'}`} />
              <span>
                {isChecking
                  ? 'Checking API...'
                  : health
                    ? health.database_connected
                      ? 'Backend Connected'
                      : 'Backend Connected (DB Fallback)'
                    : 'Offline / Standalone'}
              </span>
            </div>

            <div className="status-badge">
              <Sparkles size={14} color="#38bdf8" />
              <span>
                {health?.gemini_configured
                  ? 'Gemini Ready • Knowledge Base'
                  : 'Knowledge-Base Mode • Local Index'}
              </span>
            </div>

            <button
              onClick={checkBackendStatus}
              title="Refresh health check"
              style={{
                background: 'transparent',
                border: 'none',
                color: '#94a3b8',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center'
              }}
            >
              <RefreshCw size={14} className={isChecking ? 'animate-spin' : ''} />
            </button>
          </div>
        </div>

        <div className="header-intro">
          <h1>AI-Powered Project Analysis, Research Guidance & Development Planning</h1>
          <p>
            Submit your research or development idea to automatically identify canonical domain taxonomy,
            retrieve peer-reviewed literature and benchmark datasets, select optimal algorithms, estimate
            6-factor complexity, and generate dynamic dependency roadmaps.
          </p>
        </div>
      </div>
    </header>
  )
}
