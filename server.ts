import dotenv from 'dotenv'
import express from 'express'
import path from 'node:path'
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import { createServer as createViteServer } from 'vite'
import { resolveProjectDomain } from './server/domainTaxonomy.ts'
import {
  getApprovedResources,
  getKnowledgeCounts,
  getKnowledgeIntegrityReport,
  retrieveKnowledge,
  searchCollection,
} from './server/knowledgeStore.ts'
import {
  approveAndIndexResource,
  buildResourceRequirementReport,
  validateCandidateResource,
} from './server/resourceAnalyzerService.ts'
import {
  GeminiServiceError,
  generateDomainTechnologies,
  generateWithGemini,
  getGeminiConfigStatus,
  runGroundedAnalysis,
} from './server/geminiService.ts'
import { estimateComplexity } from './server/complexityService.ts'
import { generateDynamicRoadmap } from './server/roadmapService.ts'
import { generateDocxReport, generatePdfReport, generatePptxReport } from './server/reportService.ts'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
// Load root .env first, then local Python backend_project/.env without overriding existing process env vars
dotenv.config({ path: path.resolve(__dirname, '.env'), override: false })
dotenv.config({ path: path.resolve(__dirname, 'backend_project/.env'), override: false })

const PORT = Number(process.env.PORT) || 3000
const API_V1 = (process.env.API_V1_STR || '/api/v1').replace(/\/$/, '')
const PROJECT_NAME = process.env.PROJECT_NAME || 'AI Innovation Mentor'
const VERSION = process.env.VERSION || '1.0.0'
const MAX_HISTORY = 100
const MAX_TITLE_LENGTH = 300
const MAX_DESCRIPTION_LENGTH = 10000

const inMemoryProjects: any[] = []

function successResponse<T>(res: express.Response, data: T, message = 'OK', statusCode = 200) {
  return res.status(statusCode).json({
    status: 'success',
    data,
    message,
  })
}

function errorResponse(res: express.Response, message: string, statusCode = 500, errors?: any) {
  return res.status(statusCode).json({
    status: 'error',
    data: null,
    message,
    ...(errors ? { errors } : {}),
  })
}

async function handleAnalyze(req: express.Request, res: express.Response) {
  const rawDescription = req.body?.description ?? req.body?.project_description
  if (typeof rawDescription !== 'string' || !rawDescription.trim()) {
    return errorResponse(
      res,
      'Project description cannot be empty. Please provide a description of your project idea.',
      400
    )
  }
  const description = rawDescription.trim()
  if (description.length > MAX_DESCRIPTION_LENGTH) {
    return errorResponse(
      res,
      `Project description is too long (maximum ${MAX_DESCRIPTION_LENGTH} characters).`,
      400
    )
  }

  const rawTitle = typeof req.body?.title === 'string' ? req.body.title.trim() : ''
  if (rawTitle.length > MAX_TITLE_LENGTH) {
    return errorResponse(res, `Project title is too long (maximum ${MAX_TITLE_LENGTH} characters).`, 400)
  }
  const title =
    rawTitle ||
    description
      .split(/\s+/)
      .slice(0, 6)
      .join(' ')
      .replace(/\b\w/g, (c) => c.toUpperCase()) ||
    'AI Innovation Project'
  const suppliedDomain = typeof req.body?.domain === 'string' && req.body.domain.trim() ? req.body.domain.trim() : undefined

  try {
    // 1. Resolve canonical domain
    const { domain: canonicalDomain, source: domainSource } = await resolveProjectDomain({
      title,
      description,
      suppliedDomain,
      classifyWithGemini: process.env.GEMINI_API_KEY?.trim()
        ? async (prompt) => generateWithGemini(prompt)
        : undefined,
    })

    // 2. Grounded retrieval from the 616-record organized knowledge base
    const query = `Project Title:\n${title}\n\nProject Description:\n${description}\n\nProject Domain:\n${canonicalDomain}`
    const knowledge = retrieveKnowledge(query, canonicalDomain)

    // 3. Gemini LLM grounded synthesis when GEMINI_API_KEY is configured.
    //    When the key is unset, return the real knowledge-base retrieval, complexity,
    //    and roadmap results with an explicit notice (no fabricated LLM text).
    const geminiConfigured = Boolean(process.env.GEMINI_API_KEY?.trim())
    let analysis: Record<string, any>
    if (geminiConfigured) {
      analysis = await runGroundedAnalysis({
        title,
        description,
        domain: canonicalDomain,
        knowledge,
      })
      analysis.llm_enabled = true
    } else {
      const technologies = generateDomainTechnologies(canonicalDomain, knowledge.recommended_algorithms)
      analysis = {
        domain: canonicalDomain,
        status: 'ready',
        llm_enabled: false,
        llm_notice:
          'GEMINI_API_KEY is not configured. Showing real knowledge-base retrieval (616 curated records), deterministic 6-factor complexity, dynamic roadmap, and PDF/DOCX/PPTX export. Add GEMINI_API_KEY in Settings > Secrets to enable Gemini AI narrative synthesis.',
        recommended_models: knowledge.recommended_algorithms.map((a) => a.name).filter(Boolean),
        recommended_algorithms: knowledge.recommended_algorithms,
        recommended_technologies: technologies,
        recommended_datasets: knowledge.relevant_datasets,
        research_guidance: knowledge.relevant_papers.map((p) => ({
          paper: p.title,
          paper_id: p.paper_id || p.id,
          year: p.year,
          domain: p.domain,
          url: p.url,
          relevance: 'Retrieved directly from curated knowledge base.',
        })),
        risk_analysis: [],
        improvements: [],
      }
    }

    analysis.domain = canonicalDomain
    analysis.detected_domain = canonicalDomain
    analysis.domain_source = domainSource
    analysis.paper_retrieval_mode = knowledge.paper_retrieval_mode
    analysis.papers_retrieved_count = knowledge.relevant_papers.length
    analysis.algorithm_retrieval_mode = knowledge.algorithm_retrieval_mode
    analysis.algorithms_retrieved_count = knowledge.recommended_algorithms.length

    // 4. Deterministic 6-factor complexity estimation
    const complexity = estimateComplexity({
      title,
      description,
      domain: canonicalDomain,
      algorithms: knowledge.recommended_algorithms,
      datasets: knowledge.relevant_datasets,
      papers: knowledge.relevant_papers,
      similarProjects: knowledge.similar_projects,
      technologies: analysis.recommended_technologies || [],
      algorithmRetrievalMode: knowledge.algorithm_retrieval_mode,
    })
    analysis.complexity = complexity

    // 5. Dynamic domain-aware project roadmap
    const roadmap = generateDynamicRoadmap({
      projectTitle: title,
      domain: canonicalDomain,
      description,
      algorithms: knowledge.recommended_algorithms,
      technologies: analysis.recommended_technologies || [],
      datasets: knowledge.relevant_datasets,
      papers: knowledge.relevant_papers,
      similarProjects: knowledge.similar_projects,
      complexity,
    })
    analysis.roadmap = roadmap

    const projectId = `proj_${inMemoryProjects.length + 1}`
    const projectDoc = {
      project_id: projectId,
      title,
      description,
      domain: canonicalDomain,
      detected_domain: canonicalDomain,
      normalized_domain: canonicalDomain,
      domain_source: domainSource,
      is_domain_detected: domainSource !== 'supplied',
      paper_retrieval_mode: knowledge.paper_retrieval_mode,
      papers_retrieved_count: knowledge.relevant_papers.length,
      algorithm_retrieval_mode: knowledge.algorithm_retrieval_mode,
      algorithms_retrieved_count: knowledge.recommended_algorithms.length,
      analysis,
      complexity,
      roadmap,
      validation_strategy: roadmap.validation_strategy,
      risks: roadmap.risks,
      similar_projects: knowledge.similar_projects,
      algorithms: knowledge.recommended_algorithms,
      technologies: analysis.recommended_technologies || [],
      datasets: knowledge.relevant_datasets,
      papers: knowledge.relevant_papers,
      traceability: {
        domain: canonicalDomain,
        paper_ids: knowledge.relevant_papers.map((p) => p.paper_id || p.id).filter(Boolean),
        dataset_ids: knowledge.relevant_datasets.map((d) => d.dataset_id || d.id).filter(Boolean),
        algorithm_ids: knowledge.recommended_algorithms.map((a) => a.algorithm_id || a.id).filter(Boolean),
        similar_project_ids: knowledge.similar_projects.map((sp) => sp.id).filter(Boolean),
        complexity_score: complexity.score,
        complexity_level: complexity.level,
        algorithm_retrieval_mode: knowledge.algorithm_retrieval_mode,
        paper_retrieval_mode: knowledge.paper_retrieval_mode,
      },
      created_at: new Date().toISOString(),
    }

    inMemoryProjects.unshift(projectDoc)
    if (inMemoryProjects.length > MAX_HISTORY) {
      inMemoryProjects.length = MAX_HISTORY
    }
    return successResponse(res, projectDoc, 'Project analyzed successfully')
  } catch (err: any) {
    if (err instanceof GeminiServiceError) {
      return errorResponse(res, err.message, err.statusCode, { error_type: err.errorType })
    }
    console.error('[analyze] unexpected error:', err?.message || err)
    return errorResponse(res, `Failed to analyze project: ${err?.message || 'Unknown error'}`, 500)
  }
}

function resolveProjectData(req: express.Request): { data?: any; error?: { status: number; message: string } } {
  if (req.body?.project_data && typeof req.body.project_data === 'object' && !Array.isArray(req.body.project_data)) {
    return { data: req.body.project_data }
  }
  const projectId = req.body?.project_id
  if (typeof projectId === 'string' && projectId.trim()) {
    const found = inMemoryProjects.find((p) => p.project_id === projectId.trim())
    if (!found) {
      return { error: { status: 404, message: `Project with ID '${projectId}' not found.` } }
    }
    return { data: found }
  }
  return {
    error: {
      status: 400,
      message: "Either 'project_id' or 'project_data' must be supplied to generate a report.",
    },
  }
}

async function startServer() {
  const app = express()
  app.use(express.json({ limit: '5mb' }))

  // Health endpoints
  const healthHandler = (_req: express.Request, res: express.Response) => {
    const counts = getKnowledgeCounts()
    const gemini = getGeminiConfigStatus()
    return successResponse(
      res,
      {
        service: PROJECT_NAME,
        status: 'healthy',
        version: VERSION,
        database_connected: false,
        storage_mode: 'in_memory_fallback',
        gemini_configured: gemini.configured,
        gemini_model: gemini.resolved_model,
        knowledge_base_records: counts,
      },
      'Backend is operating normally'
    )
  }
  app.get('/health', healthHandler)
  app.get(`${API_V1}/health`, healthHandler)

  // Knowledge stats & direct search
  app.get(`${API_V1}/knowledge/stats`, (_req, res) => {
    return successResponse(res, getKnowledgeIntegrityReport(), 'Knowledge base statistics retrieved')
  })

  app.get(`${API_V1}/papers/search`, (req, res) => {
    const q = String(req.query.q || '').trim()
    const domain = req.query.domain ? String(req.query.domain) : null
    const limit = Math.min(20, Math.max(1, Number(req.query.limit) || 5))
    return successResponse(res, searchCollection('paper', q, limit, domain), 'Papers retrieved')
  })

  app.get(`${API_V1}/datasets/search`, (req, res) => {
    const q = String(req.query.q || '').trim()
    const domain = req.query.domain ? String(req.query.domain) : null
    const limit = Math.min(20, Math.max(1, Number(req.query.limit) || 5))
    return successResponse(res, searchCollection('dataset', q, limit, domain), 'Datasets retrieved')
  })

  app.get(`${API_V1}/algorithms/search`, (req, res) => {
    const q = String(req.query.q || '').trim()
    const domain = req.query.domain ? String(req.query.domain) : null
    const limit = Math.min(20, Math.max(1, Number(req.query.limit) || 5))
    return successResponse(res, searchCollection('algorithm', q, limit, domain), 'Algorithms retrieved')
  })

  // Project analysis & RAG endpoints
  app.post(`${API_V1}/project/analyze`, handleAnalyze)
  app.post(`${API_V1}/rag/analyze`, handleAnalyze)
  app.post('/rag/analyze', handleAnalyze)

  // Project history (in-memory fallback)
  app.get(`${API_V1}/project/history`, (_req, res) => {
    return successResponse(res, inMemoryProjects, 'Project history retrieved successfully')
  })

  // Report generation (PDF / DOCX / PPTX)
  app.post(`${API_V1}/project/report/pdf`, async (req, res) => {
    const resolved = resolveProjectData(req)
    if (resolved.error) return errorResponse(res, resolved.error.message, resolved.error.status)
    try {
      const { buffer, filename, mediaType } = await generatePdfReport(resolved.data)
      res.setHeader('Content-Type', mediaType)
      res.setHeader('Content-Disposition', `attachment; filename="${filename}"`)
      return res.send(buffer)
    } catch (err: any) {
      return errorResponse(res, `Failed to generate PDF report: ${err?.message || err}`, 500)
    }
  })

  app.post(`${API_V1}/project/report/docx`, async (req, res) => {
    const resolved = resolveProjectData(req)
    if (resolved.error) return errorResponse(res, resolved.error.message, resolved.error.status)
    try {
      const { buffer, filename, mediaType } = await generateDocxReport(resolved.data)
      res.setHeader('Content-Type', mediaType)
      res.setHeader('Content-Disposition', `attachment; filename="${filename}"`)
      return res.send(buffer)
    } catch (err: any) {
      return errorResponse(res, `Failed to generate DOCX report: ${err?.message || err}`, 500)
    }
  })

  const pptxHandler = async (req: express.Request, res: express.Response) => {
    const resolved = resolveProjectData(req)
    if (resolved.error) return errorResponse(res, resolved.error.message, resolved.error.status)
    try {
      const { buffer, filename, mediaType } = await generatePptxReport(resolved.data)
      res.setHeader('Content-Type', mediaType)
      res.setHeader('Content-Disposition', `attachment; filename="${filename}"`)
      return res.send(buffer)
    } catch (err: any) {
      return errorResponse(res, `Failed to generate PPTX presentation: ${err?.message || err}`, 500)
    }
  }
  app.post(`${API_V1}/project/report/pptx`, pptxHandler)
  app.post(`${API_V1}/project/report/ppt`, pptxHandler)

  // Project Resource Requirement Analyzer & Approval Pipeline
  app.post(`${API_V1}/resources/requirements`, (req, res) => {
    const resolved = resolveProjectData(req)
    if (resolved.error) return errorResponse(res, resolved.error.message, resolved.error.status)
    return successResponse(
      res,
      buildResourceRequirementReport(resolved.data),
      'Resource requirement report generated'
    )
  })

  app.post(`${API_V1}/resources/validate`, (req, res) => {
    if (!req.body || typeof req.body !== 'object' || Array.isArray(req.body)) {
      return errorResponse(res, 'Resource submission payload must be a JSON object.', 400)
    }
    const result = validateCandidateResource(req.body)
    return successResponse(res, result, 'Resource validated — explicit approval required before indexing')
  })

  app.post(`${API_V1}/resources/approve`, (req, res) => {
    if (!req.body || typeof req.body !== 'object' || Array.isArray(req.body)) {
      return errorResponse(res, 'Resource approval payload must be a JSON object.', 400)
    }
    try {
      const result = approveAndIndexResource(req.body)
      return successResponse(
        res,
        result,
        result.retrieval_verified
          ? 'Resource approved, indexed, and verified for retrieval'
          : 'Resource approved and stored (manual verification recommended)'
      )
    } catch (err: any) {
      const status = typeof err?.statusCode === 'number' ? err.statusCode : 400
      return errorResponse(res, err?.message || 'Failed to approve resource.', status)
    }
  })

  app.get(`${API_V1}/resources/approved`, (_req, res) => {
    return successResponse(
      res,
      { records: getApprovedResources(), counts: getKnowledgeCounts() },
      'Approved resources retrieved'
    )
  })

  // Serve frontend (Vite dev middleware in dev, static dist in prod)
  const distDir = path.resolve(__dirname, 'dist')
  const isProd = process.env.NODE_ENV === 'production' && fs.existsSync(distDir)

  if (isProd) {
    app.use(express.static(distDir))
    app.use((_req, res) => {
      res.sendFile(path.join(distDir, 'index.html'))
    })
  } else {
    const vite = await createViteServer({
      configFile: path.resolve(__dirname, 'vite.config.ts'),
      server: { middlewareMode: true, hmr: false },
      appType: 'spa',
    })
    app.use(vite.middlewares)
  }

  app.listen(PORT, '0.0.0.0', () => {
    const integrity = getKnowledgeIntegrityReport()
    const gemini = getGeminiConfigStatus()
    const counts = integrity.counts
    console.log(
      `[AI Innovation Mentor] Server listening on http://0.0.0.0:${PORT} | KB: ${counts.papers} papers, ${counts.datasets} datasets, ${counts.algorithms} algorithms, ${counts.projects} projects | Gemini configured: ${gemini.configured} (model=${gemini.resolved_model})`
    )
    if (gemini.configured_model_deprecated) {
      console.warn(
        `[AI Innovation Mentor] Configured GEMINI_MODEL is deprecated; falling back to '${gemini.resolved_model}'.`
      )
    }
    if (!gemini.configured) {
      console.warn(
        '[AI Innovation Mentor] GEMINI_API_KEY is unset; running in Knowledge-Base Mode (no fabricated LLM output). Set it in Settings > Secrets or backend_project/.env.'
      )
    }
    console.log(
      `[AI Innovation Mentor] KB audit: dupes(papers=${integrity.duplicate_paper_titles}, datasets=${integrity.duplicate_dataset_titles}, algos=${integrity.duplicate_algorithm_titles}, projects=${integrity.duplicate_project_titles}), misclassified_dataset_surveys=${integrity.misclassified_dataset_surveys}, algos_without_domain=${integrity.algorithms_missing_domain} (deduplicated & handled at retrieval time).`
    )
  })
}

startServer().catch((err) => {
  console.error('[AI Innovation Mentor] Failed to start server:', err)
  process.exit(1)
})
