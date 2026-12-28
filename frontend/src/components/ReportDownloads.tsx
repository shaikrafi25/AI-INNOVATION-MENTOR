import React, { useState } from 'react'
import { FileText, Presentation, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import { api, normalizeErrorMessage } from '../services/api'
import type { ProjectAnalysisData } from '../types'

interface ReportDownloadsProps {
  data: ProjectAnalysisData
}

export const ReportDownloads: React.FC<ReportDownloadsProps> = ({ data }) => {
  const [downloadingFormat, setDownloadingFormat] = useState<string | null>(null)
  const [statusMessage, setStatusMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null)

  const handleDownload = async (format: 'pdf' | 'docx' | 'pptx') => {
    if (downloadingFormat) return // prevent duplicate downloads
    setDownloadingFormat(format)
    setStatusMessage(null)

    try {
      const filename = await api.downloadReport(format, data)
      setStatusMessage({
        type: 'success',
        text: `Successfully generated and downloaded: ${filename}`
      })
    } catch (err: any) {
      setStatusMessage({
        type: 'error',
        text: `Failed to download ${format.toUpperCase()} report: ${normalizeErrorMessage(err)}`
      })
    } finally {
      setDownloadingFormat(null)
    }
  }

  return (
    <section className="download-card" id="reports">
      <div style={{ maxWidth: '750px', margin: '0 auto' }}>
        <h2 style={{ fontSize: '1.75rem', fontWeight: 800, marginBottom: '0.5rem' }}>
          Generate Project Documentation & Presentations
        </h2>
        <p style={{ color: '#94a3b8', fontSize: '0.95rem', lineHeight: 1.6 }}>
          Download publication-ready project documents dynamically rendered from this analysis.
          Both documents and slides share identical verified research evidence and roadmap milestones.
        </p>

        {statusMessage && (
          <div
            className="toast-fade"
            style={{
              margin: '1.25rem auto 0',
              padding: '0.75rem 1.25rem',
              borderRadius: 'var(--radius-md)',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.5rem',
              fontSize: '0.85rem',
              fontWeight: 600,
              background: statusMessage.type === 'success' ? 'rgba(16, 185, 129, 0.2)' : 'rgba(239, 68, 68, 0.2)',
              border: `1px solid ${statusMessage.type === 'success' ? '#10b981' : '#ef4444'}`,
              color: '#ffffff'
            }}
          >
            {statusMessage.type === 'success' ? (
              <CheckCircle size={16} color="#34d399" />
            ) : (
              <AlertCircle size={16} color="#f87171" />
            )}
            <span>{statusMessage.text}</span>
          </div>
        )}

        <div className="download-btn-group">
          {/* PDF Download */}
          <button
            type="button"
            className="btn btn-download"
            onClick={() => handleDownload('pdf')}
            disabled={downloadingFormat !== null}
          >
            {downloadingFormat === 'pdf' ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Compiling PDF...
              </>
            ) : (
              <>
                <FileText size={18} color="#dc2626" />
                Download PDF
              </>
            )}
          </button>

          {/* Word DOCX Download */}
          <button
            type="button"
            className="btn btn-download"
            onClick={() => handleDownload('docx')}
            disabled={downloadingFormat !== null}
          >
            {downloadingFormat === 'docx' ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Compiling Word DOCX...
              </>
            ) : (
              <>
                <FileText size={18} color="#2563eb" />
                Download Word DOCX
              </>
            )}
          </button>

          {/* PowerPoint PPTX Download */}
          <button
            type="button"
            className="btn btn-download"
            onClick={() => handleDownload('pptx')}
            disabled={downloadingFormat !== null}
          >
            {downloadingFormat === 'pptx' ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Rendering 16 Slides...
              </>
            ) : (
              <>
                <Presentation size={18} color="#ea580c" />
                Download PowerPoint
              </>
            )}
          </button>
        </div>

        <div style={{ marginTop: '1.25rem', fontSize: '0.75rem', color: '#64748b' }}>
          * Deterministically generated via pdfkit (PDF), docx (DOCX), and pptxgenjs (PPTX).
        </div>
      </div>
    </section>
  )
}
