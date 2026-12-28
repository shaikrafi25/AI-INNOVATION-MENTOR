// frontend/src/services/api.ts

import type {
  ApiResponse,
  ApprovedResourceRecord,
  BackendHealth,
  ProjectAnalysisData,
  ResourceRequirementReport,
  ResourceSubmission,
  ResourceValidationResult,
} from '../types'

function resolveApiBaseUrl(): string {
  const configured = (import.meta.env.VITE_API_BASE_URL || '').trim().replace(/\/$/, '')
  // In single-process Node/Vite mode, ignore stale local port 8000 backend URLs from env
  if (!configured || /^https?:\/\/(127\.0\.0\.1|localhost):8000$/i.test(configured)) {
    return ''
  }
  return configured
}

const API_BASE_URL = resolveApiBaseUrl()
const API_V1 = `${API_BASE_URL}/api/v1`

export class ApiError extends Error {
  statusCode: number
  details?: any

  constructor(message: string, statusCode: number = 500, details?: any) {
    super(message)
    this.name = 'ApiError'
    this.statusCode = statusCode
    this.details = details
  }
}

export function safeHttpUrl(url?: string | null): string | null {
  if (!url || typeof url !== 'string') return null
  const trimmed = url.trim()
  if (!trimmed) return null
  try {
    const parsed = new URL(trimmed)
    return parsed.protocol === 'http:' || parsed.protocol === 'https:' ? parsed.toString() : null
  } catch {
    return null
  }
}

export function normalizeErrorMessage(error: any): string {
  if (error instanceof ApiError) {
    if (error.statusCode === 429) {
      return 'AI service quota is currently unavailable. Please try again later.'
    }
    if (error.statusCode === 400) {
      return error.message || 'Invalid request. Please check your project input.'
    }
    if (error.statusCode === 404) {
      return 'Requested project or report could not be found.'
    }
    if (error.statusCode === 503 || error.statusCode === 403) {
      return error.message || 'AI service configuration is required. Please check Settings > Secrets.'
    }
    if (error.statusCode >= 500) {
      return 'Backend analysis failure. Please retry your request.'
    }
    if (error.statusCode === 0 || error.message?.includes('Failed to fetch') || error.message?.includes('NetworkError')) {
      return 'Unable to connect to the AI Innovation Mentor backend.'
    }
    return error.message
  }

  if (error && typeof error === 'object' && error.message) {
    const msg = String(error.message)
    if (msg.includes('Failed to fetch') || msg.includes('NetworkError') || msg.includes('Load failed')) {
      return 'Unable to connect to the AI Innovation Mentor backend.'
    }
    return msg
  }

  return 'An unexpected error occurred while communicating with the server.'
}

export function normalizeProjectAnalysisData(raw: any): ProjectAnalysisData {
  if (!raw || typeof raw !== 'object') return raw

  // Normalize papers (supports both nested ChromaDB records and flat payloads)
  const rawPapers = Array.isArray(raw.papers) ? raw.papers : []
  const papers = rawPapers.map((p: any) => {
    if (!p || typeof p !== 'object') return p
    const meta = p.metadata && typeof p.metadata === 'object' ? p.metadata : {}
    return {
      ...p,
      paper_id: p.paper_id || meta.paper_id || p.id || meta.id,
      title: p.title || meta.title || p.name || 'Untitled Paper',
      authors: p.authors ?? meta.authors,
      year: p.year ?? meta.year,
      domain: p.domain || meta.domain,
      url: p.url || meta.url || p.link,
      summary: p.summary || p.abstract || meta.abstract || p.content,
    }
  })

  // Normalize datasets
  const rawDatasets = Array.isArray(raw.datasets) ? raw.datasets : []
  const datasets = rawDatasets.map((d: any) => {
    if (!d || typeof d !== 'object') return d
    const meta = d.metadata && typeof d.metadata === 'object' ? d.metadata : {}
    return {
      ...d,
      dataset_id: d.dataset_id || meta.dataset_id || d.id || meta.id,
      id: d.id || meta.id || d.dataset_id || meta.dataset_id,
      name: d.name || meta.name || d.title || meta.title || 'Domain Dataset',
      title: d.title || meta.title || d.name || meta.name,
      domain: d.domain || meta.domain,
      task: d.task || meta.task,
      source_url: d.source_url || d.url || meta.url || meta.source,
      url: d.url || d.source_url || meta.url || meta.source,
      description: d.description || meta.description || d.reason || d.content,
    }
  })

  // Normalize algorithms (merge ChromaDB metadata with LLM rationale when available)
  const enrichedByKey = new Map<string, any>()
  const llmAlgos = Array.isArray(raw.analysis?.recommended_algorithms)
    ? raw.analysis.recommended_algorithms
    : []
  for (const ea of llmAlgos) {
    if (ea && typeof ea === 'object') {
      if (ea.algorithm_id) enrichedByKey.set(String(ea.algorithm_id).toLowerCase(), ea)
      if (ea.name) enrichedByKey.set(String(ea.name).trim().toLowerCase(), ea)
    }
  }

  const rawAlgorithms = Array.isArray(raw.algorithms) ? raw.algorithms : []
  const algorithms = rawAlgorithms.map((a: any) => {
    if (!a || typeof a !== 'object') return a
    const meta = a.metadata && typeof a.metadata === 'object' ? a.metadata : {}
    const id = a.algorithm_id || meta.algorithm_id || a.id || meta.id
    const name = a.name || meta.name || a.title || meta.title || 'Machine Learning Algorithm'
    const enriched =
      (id ? enrichedByKey.get(String(id).toLowerCase()) : undefined) ||
      enrichedByKey.get(String(name).trim().toLowerCase())

    return {
      ...a,
      algorithm_id: id,
      id,
      name,
      category: a.category || meta.category || enriched?.category,
      complexity: a.complexity || meta.complexity || enriched?.complexity,
      problem_types: a.problem_types || meta.problem_types || enriched?.problem_types,
      applications:
        a.applications ||
        a.recommended_applications ||
        meta.recommended_applications ||
        enriched?.applications,
      source: a.source || meta.source || enriched?.source || (id ? 'knowledge_base' : 'implementation_reasoning'),
      rationale: a.rationale || a.reason || enriched?.reason || enriched?.rationale,
    }
  })

  // Ensure traceability reflects normalized identifiers when omitted by backend
  const traceability = raw.traceability || {
    domain: raw.domain || raw.detected_domain,
    paper_ids: papers.map((p: any) => p.paper_id).filter(Boolean),
    dataset_ids: datasets.map((d: any) => d.dataset_id || d.id).filter(Boolean),
    algorithm_ids: algorithms.map((a: any) => a.algorithm_id || a.id).filter(Boolean),
    similar_project_ids: Array.isArray(raw.similar_projects)
      ? raw.similar_projects.map((sp: any) => sp?.id || sp?.metadata?.project_id).filter(Boolean)
      : [],
    complexity_score: raw.complexity?.score,
    complexity_level: raw.complexity?.level,
    algorithm_retrieval_mode: raw.algorithm_retrieval_mode,
    paper_retrieval_mode: raw.paper_retrieval_mode,
  }

  return {
    ...raw,
    papers,
    datasets,
    algorithms,
    traceability,
  }
}

export const api = {
  /**
   * Check backend health and status
   */
  async checkHealth(): Promise<BackendHealth> {
    try {
      const response = await fetch(`${API_V1}/health`, {
        method: 'GET',
        headers: { 'Accept': 'application/json' }
      })
      if (!response.ok) {
        throw new ApiError(`Health check failed with status ${response.status}`, response.status)
      }
      const json: ApiResponse<BackendHealth> = await response.json()
      return json.data
    } catch (err: any) {
      if (err instanceof ApiError) throw err
      throw new ApiError('Unable to connect to the AI Innovation Mentor backend.', 0, err)
    }
  },

  /**
   * Submit project idea for domain-aware RAG analysis
   */
  async analyzeProject(payload: {
    title?: string
    description: string
    domain?: string
  }): Promise<ProjectAnalysisData> {
    try {
      const response = await fetch(`${API_V1}/project/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        body: JSON.stringify(payload)
      })

      if (!response.ok) {
        let errMessage = `Analysis request failed with status ${response.status}`
        let errorDetails = null
        try {
          const errJson = await response.json()
          errMessage = errJson.message || errMessage
          errorDetails = errJson.errors || null
        } catch {
          // ignore json parse error
        }

        if (response.status === 429) {
          throw new ApiError('AI service quota is currently unavailable. Please try again later.', 429)
        }
        throw new ApiError(errMessage, response.status, errorDetails)
      }

      const json: ApiResponse<ProjectAnalysisData> = await response.json()
      return normalizeProjectAnalysisData(json.data)
    } catch (err: any) {
      if (err instanceof ApiError) throw err
      throw new ApiError('Unable to connect to the AI Innovation Mentor backend.', 0, err)
    }
  },

  /**
   * Download project report in PDF, DOCX, or PPTX format
   */
  async downloadReport(
    format: 'pdf' | 'docx' | 'pptx',
    projectOrId: ProjectAnalysisData | string
  ): Promise<string> {
    const endpoint = `${API_V1}/project/report/${format}`
    const requestBody = typeof projectOrId === 'string'
      ? { project_id: projectOrId }
      : { project_data: projectOrId }

    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(requestBody)
      })

      if (!response.ok) {
        let errMessage = `Report download failed (${response.status})`
        try {
          const errJson = await response.json()
          errMessage = errJson.message || errMessage
        } catch {
          // ignore
        }
        throw new ApiError(errMessage, response.status)
      }

      // Extract filename from Content-Disposition header if available
      let filename = `ai_innovation_mentor_report.${format}`
      const disposition = response.headers.get('Content-Disposition')
      if (disposition && disposition.includes('filename=')) {
        const matches = disposition.match(/filename="?([^"]+)"?/)
        if (matches && matches[1]) {
          filename = matches[1].trim()
        }
      }

      // Convert to blob and trigger browser download
      const blob = await response.blob()
      const downloadUrl = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = downloadUrl
      link.download = filename
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(downloadUrl)

      return filename
    } catch (err: any) {
      if (err instanceof ApiError) throw err
      throw new ApiError('Unable to connect to the AI Innovation Mentor backend.', 0, err)
    }
  },

  /**
   * Generate a complexity-scaled Project Resource Requirement Report
   */
  async getResourceRequirements(projectOrId: ProjectAnalysisData | string): Promise<ResourceRequirementReport> {
    const requestBody = typeof projectOrId === 'string'
      ? { project_id: projectOrId }
      : { project_data: projectOrId }
    const response = await fetch(`${API_V1}/resources/requirements`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(requestBody),
    })
    const json: ApiResponse<ResourceRequirementReport> = await response.json()
    if (!response.ok) {
      throw new ApiError(json.message || 'Failed to generate resource requirements.', response.status)
    }
    return json.data
  },

  /**
   * Validate a user-provided resource WITHOUT modifying the knowledge base
   */
  async validateResource(submission: ResourceSubmission): Promise<ResourceValidationResult> {
    const response = await fetch(`${API_V1}/resources/validate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(submission),
    })
    const json: ApiResponse<ResourceValidationResult> = await response.json()
    if (!response.ok) {
      throw new ApiError(json.message || 'Failed to validate resource.', response.status)
    }
    return json.data
  },

  /**
   * Explicitly approve and index a validated resource into the knowledge base
   */
  async approveResource(
    submission: ResourceSubmission
  ): Promise<{ record: ApprovedResourceRecord; retrieval_verified: boolean; validation: ResourceValidationResult }> {
    const response = await fetch(`${API_V1}/resources/approve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify({ ...submission, explicit_approval: true }),
    })
    const json = await response.json()
    if (!response.ok) {
      throw new ApiError(json.message || 'Failed to approve and index resource.', response.status)
    }
    return json.data
  },

  /**
   * Fetch all user-approved indexed resources
   */
  async getApprovedResources(): Promise<{ records: ApprovedResourceRecord[]; counts: Record<string, number> }> {
    const response = await fetch(`${API_V1}/resources/approved`, {
      method: 'GET',
      headers: { 'Accept': 'application/json' },
    })
    const json = await response.json()
    if (!response.ok) {
      throw new ApiError(json.message || 'Failed to load approved resources.', response.status)
    }
    return json.data
  },
}
