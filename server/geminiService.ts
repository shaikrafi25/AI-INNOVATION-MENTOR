import { GoogleGenAI } from '@google/genai'
import { stripMarkdownFences } from './domainTaxonomy.ts'
import type { RetrievedItem } from './knowledgeStore.ts'

export interface KnowledgeBundle {
  similar_projects: RetrievedItem[]
  recommended_algorithms: RetrievedItem[]
  relevant_datasets: RetrievedItem[]
  relevant_papers: RetrievedItem[]
  paper_retrieval_mode: string
  algorithm_retrieval_mode: string
}

const DEPRECATED_MODELS = new Set([
  'gemini-1.5-flash',
  'gemini-1.5-pro',
  'gemini-pro',
  'gemini-2.0-flash',
  'gemini-2.0-pro',
  'gemini-2.0-flash-thinking',
  'lyria-realtime-exp',
])

export function resolveModel(): string {
  const envModel = process.env.GEMINI_MODEL?.trim()
  if (envModel && !DEPRECATED_MODELS.has(envModel)) {
    return envModel
  }
  return 'gemini-helium'
}

export function getGeminiConfigStatus() {
  const envModel = process.env.GEMINI_MODEL?.trim() || ''
  return {
    configured: Boolean(process.env.GEMINI_API_KEY?.trim()),
    resolved_model: resolveModel(),
    configured_model_deprecated: Boolean(envModel && DEPRECATED_MODELS.has(envModel)),
  }
}

function sanitizeExternalUrl(url: unknown): string {
  const raw = String(url ?? '').trim()
  if (!raw) return ''
  try {
    const parsed = new URL(raw)
    return parsed.protocol === 'http:' || parsed.protocol === 'https:' ? parsed.toString() : ''
  } catch {
    return ''
  }
}

export function parseGeminiJson(rawText: string): Record<string, any> {
  const cleaned = stripMarkdownFences(rawText)
  try {
    const parsed = JSON.parse(cleaned)
    if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
      return parsed
    }
  } catch {
    // Try extracting the outermost JSON object if the model added surrounding text
    const start = cleaned.indexOf('{')
    const end = cleaned.lastIndexOf('}')
    if (start !== -1 && end > start) {
      try {
        const extracted = JSON.parse(cleaned.slice(start, end + 1))
        if (extracted && typeof extracted === 'object' && !Array.isArray(extracted)) {
          return extracted
        }
      } catch {
        // Fall through to structured error
      }
    }
  }
  throw new GeminiServiceError(
    'Gemini returned an invalid JSON analysis response. Please retry your request.',
    502,
    'invalid_json_response'
  )
}

let aiClient: GoogleGenAI | null = null
let cachedApiKey: string | null = null

function getAiClient(): GoogleGenAI {
  const apiKey = process.env.GEMINI_API_KEY?.trim()
  if (!apiKey) {
    throw new GeminiServiceError('GEMINI_API_KEY is not configured. Please add it in Settings > Secrets.', 503, 'missing_api_key')
  }
  if (!aiClient || cachedApiKey !== apiKey) {
    aiClient = new GoogleGenAI({
      apiKey,
      httpOptions: { headers: { 'User-Agent': 'aistudio-build' } },
    })
    cachedApiKey = apiKey
  }
  return aiClient
}

export class GeminiServiceError extends Error {
  statusCode: number
  errorType: string

  constructor(message: string, statusCode = 502, errorType = 'upstream_error') {
    super(message)
    this.name = 'GeminiServiceError'
    this.statusCode = statusCode
    this.errorType = errorType
  }
}

export async function generateWithGemini(prompt: string): Promise<string> {
  const ai = getAiClient()
  const model = resolveModel()
  const maxRetries = 2

  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      const interaction = await ai.interactions.create({
        model,
        input: prompt,
        response_format: {
          type: 'text',
          mime_type: 'application/json',
        },
        store: false,
      })

      const text = interaction.output_text?.trim()
      if (!text) {
        throw new GeminiServiceError('Gemini returned an empty response.', 502, 'empty_response')
      }
      return text
    } catch (err: any) {
      if (err instanceof GeminiServiceError) throw err
      const msg = String(err?.message || err)
      const isQuota = msg.includes('429') || msg.includes('RESOURCE_EXHAUSTED') || msg.toLowerCase().includes('quota')
      const isAuth = msg.includes('API_KEY_INVALID') || msg.includes('PERMISSION_DENIED') || msg.includes('403')
      const isNotFound = msg.includes('404') || msg.includes('NOT_FOUND') || /model .* not found/i.test(msg)
      const isTemporary =
        msg.includes('503') ||
        msg.includes('UNAVAILABLE') ||
        msg.toLowerCase().includes('high demand') ||
        msg.toLowerCase().includes('timeout')

      if (isQuota) {
        throw new GeminiServiceError(
          'AI service quota is currently unavailable. Please try again later or upgrade your API key tier in Settings > Secrets.',
          429,
          'quota_exhausted'
        )
      }
      if (isAuth) {
        throw new GeminiServiceError(
          'Gemini API key is invalid or unauthorized. Please check it in Settings > Secrets.',
          403,
          'invalid_api_key'
        )
      }
      if (isNotFound) {
        throw new GeminiServiceError(
          `Configured Gemini model '${model}' is unavailable. Set GEMINI_MODEL to 'gemini-helium' in Settings > Secrets.`,
          404,
          'model_not_found'
        )
      }
      if (!isTemporary || attempt >= maxRetries) {
        throw new GeminiServiceError(
          `AI analysis service error: ${msg}`,
          502,
          'upstream_error'
        )
      }
      await new Promise((r) => setTimeout(r, 1000 * 2 ** attempt))
    }
  }
  throw new GeminiServiceError('Gemini generation failed unexpectedly.', 502, 'upstream_error')
}

export function generateDomainTechnologies(domain: string, algorithms: any[] = []) {
  const algoNames = algorithms.map((a) => a?.name).filter(Boolean)
  const algoSummary = algoNames.length ? algoNames.slice(0, 2).join(', ') : 'selected models'
  const norm = domain.toLowerCase()

  if (norm.includes('vision')) {
    return [
      {
        name: 'Python',
        category: 'Programming Language',
        purpose: 'Primary runtime and scripting language',
        reason: 'Standard ecosystem for computer vision workflows and model pipelines.',
        relationship_to_algorithm: `Executes ${algoSummary} and pipeline logic.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'PyTorch',
        category: 'Deep Learning Framework',
        purpose: 'Deep neural network training and inference',
        reason: 'Native support for vision backbones, GPU acceleration, and autograd.',
        relationship_to_algorithm: `Directly implements ${algoSummary} neural layers and loss functions.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'TorchVision',
        category: 'Computer Vision Library',
        purpose: 'Model architectures and dataset transformations',
        reason: 'Provides pretrained vision checkpoints and standard spatial transforms.',
        relationship_to_algorithm: `Supplies baseline feature extractors matching ${algoSummary}.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'OpenCV',
        category: 'Computer Vision Library',
        purpose: 'Image preprocessing and feature manipulation',
        reason: 'High-performance resizing, normalization, color space conversion, and filtering.',
        relationship_to_algorithm: 'Prepares raw input frames into clean tensor inputs.',
        source: 'implementation_reasoning',
      },
      {
        name: 'Albumentations',
        category: 'Data Augmentation',
        purpose: 'Spatial and pixel-level image augmentation',
        reason: 'Prevents overfitting on limited datasets via flips, rotations, and color jitter.',
        relationship_to_algorithm: 'Improves generalization and robustness of vision models.',
        source: 'implementation_reasoning',
      },
    ]
  }

  if (['nlp', 'language', 'rag', 'llm', 'generative'].some((k) => norm.includes(k))) {
    return [
      {
        name: 'Python',
        category: 'Programming Language',
        purpose: 'Core application language',
        reason: 'Rich NLP ecosystem and asynchronous server support.',
        relationship_to_algorithm: `Executes pipeline orchestration for ${algoSummary}.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'PyTorch',
        category: 'Deep Learning Framework',
        purpose: 'Transformer model computation and fine-tuning',
        reason: 'Optimized GPU execution for multi-head attention and transformer blocks.',
        relationship_to_algorithm: `Underlies the computational graph for ${algoSummary}.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'Hugging Face Transformers',
        category: 'NLP Framework',
        purpose: 'Pretrained language model and tokenizer management',
        reason: 'Standardized tokenization, model loading, and inference abstractions.',
        relationship_to_algorithm: `Loads weights and handles tokenization for ${algoSummary}.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'Vector Index (ChromaDB / FAISS)',
        category: 'Vector Database',
        purpose: 'Document chunk embedding index and similarity search',
        reason: 'Fast dense retrieval with cosine and Euclidean distance queries.',
        relationship_to_algorithm: 'Supplies grounded context to the language model.',
        source: 'implementation_reasoning',
      },
      {
        name: 'Express / FastAPI',
        category: 'Backend Framework',
        purpose: 'REST API service layer for model serving',
        reason: 'High-throughput asynchronous request handling and schema validation.',
        relationship_to_algorithm: 'Exposes model endpoints to client applications.',
        source: 'implementation_reasoning',
      },
    ]
  }

  if (norm.includes('health') || norm.includes('medical')) {
    return [
      {
        name: 'Python',
        category: 'Programming Language',
        purpose: 'Core computational environment',
        reason: 'Standard for medical informatics and clinical data science.',
        relationship_to_algorithm: `Executes clinical data pipelines and ${algoSummary}.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'PyTorch',
        category: 'Deep Learning Framework',
        purpose: 'Biomedical model training and evaluation',
        reason: 'Flexible gradient computing and biomedical library integration.',
        relationship_to_algorithm: `Implements core architectures for ${algoSummary}.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'MONAI',
        category: 'Medical Imaging Toolkit',
        purpose: 'Medical imaging deep learning workflows',
        reason: 'Specialized loaders for DICOM/NIfTI formats and clinical metrics.',
        relationship_to_algorithm: `Standardizes medical volume handling for ${algoSummary}.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'Scikit-learn',
        category: 'Machine Learning',
        purpose: 'Statistical baselines and clinical evaluation metrics',
        reason: 'Reliable sensitivity, specificity, ROC-AUC, and cross-validation.',
        relationship_to_algorithm: 'Evaluates diagnostic performance and calibration.',
        source: 'implementation_reasoning',
      },
    ]
  }

  if (norm.includes('cyber') || norm.includes('security')) {
    return [
      {
        name: 'Python',
        category: 'Programming Language',
        purpose: 'Telemetry processing and anomaly detection runtime',
        reason: 'Broad support for network security and ML libraries.',
        relationship_to_algorithm: `Drives security pipelines utilizing ${algoSummary}.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'Scikit-learn',
        category: 'Machine Learning',
        purpose: 'Tabular anomaly detection and classification',
        reason: 'Robust tree ensembles and unsupervised anomaly detectors.',
        relationship_to_algorithm: `Runs ${algoSummary} on tabular network flows.`,
        source: 'implementation_reasoning',
      },
      {
        name: 'XGBoost',
        category: 'Gradient Boosting',
        purpose: 'High-performance tabular intrusion detection',
        reason: 'Fast gradient boosted decision trees for packet log classification.',
        relationship_to_algorithm: 'Complements anomaly baselines with boosted trees.',
        source: 'implementation_reasoning',
      },
      {
        name: 'NetworkX',
        category: 'Graph Analysis Library',
        purpose: 'Network graph modeling and attack path analysis',
        reason: 'Constructs relational graphs of host nodes and edges.',
        relationship_to_algorithm: 'Translates raw packet flows into graph features.',
        source: 'implementation_reasoning',
      },
    ]
  }

  return [
    {
      name: 'Python',
      category: 'Programming Language',
      purpose: 'Primary implementation language',
      reason: 'Standard ecosystem for AI and ML research.',
      relationship_to_algorithm: `Drives model training and deployment for ${algoSummary}.`,
      source: 'implementation_reasoning',
    },
    {
      name: 'PyTorch',
      category: 'Machine Learning Framework',
      purpose: 'Model computation and tensor execution',
      reason: 'Industry standard for academic AI research and deployment.',
      relationship_to_algorithm: `Executes computation graph for ${algoSummary}.`,
      source: 'implementation_reasoning',
    },
    {
      name: 'Scikit-learn',
      category: 'Machine Learning Library',
      purpose: 'Data preprocessing, feature engineering, and evaluation',
      reason: 'Standard tool for cross-validation, scaling, and baseline comparison.',
      relationship_to_algorithm: 'Preprocesses raw datasets into model-ready features.',
      source: 'implementation_reasoning',
    },
    {
      name: 'REST API Service',
      category: 'Backend Framework',
      purpose: 'Asynchronous REST API deployment',
      reason: 'Lightweight endpoint management for inference serving.',
      relationship_to_algorithm: 'Serves inference predictions to client frontends.',
      source: 'implementation_reasoning',
    },
  ]
}

export function buildKnowledgeContext(knowledge: KnowledgeBundle): string {
  const sections: string[] = ['### 1. RETRIEVED RESEARCH PAPERS']
  if (knowledge.relevant_papers.length) {
    knowledge.relevant_papers.forEach((item, idx) => {
      const m = item.metadata || {}
      sections.push(
        [
          `[${idx + 1}] Title: ${m.title || item.title || 'Untitled'}`,
          `    Paper ID: ${m.paper_id || item.id}`,
          `    Domain: ${m.domain || 'Unknown'}`,
          `    Year: ${m.year || 'N/A'}`,
          m.url ? `    URL: ${m.url}` : '',
          m.authors ? `    Authors: ${m.authors}` : '',
          item.content ? `    Summary: ${item.content.trim().slice(0, 700)}` : '',
        ]
          .filter(Boolean)
          .join('\n')
      )
    })
  } else {
    sections.push('No research papers retrieved from knowledge base.')
  }

  sections.push('\n### 2. RETRIEVED DATASETS')
  if (knowledge.relevant_datasets.length) {
    knowledge.relevant_datasets.forEach((item, idx) => {
      const m = item.metadata || {}
      sections.push(
        [
          `[${idx + 1}] Title: ${m.title || m.name || item.name || 'Untitled'}`,
          `    Dataset ID: ${m.dataset_id || item.id}`,
          `    Domain: ${m.domain || 'Unknown'}`,
          `    Task: ${m.task || 'General'}`,
          m.url ? `    URL/Source: ${m.url}` : '',
          item.content ? `    Description: ${item.content.trim().slice(0, 500)}` : '',
        ]
          .filter(Boolean)
          .join('\n')
      )
    })
  } else {
    sections.push('No datasets retrieved from knowledge base.')
  }

  sections.push('\n### 3. RETRIEVED ALGORITHMS')
  if (knowledge.recommended_algorithms.length) {
    knowledge.recommended_algorithms.forEach((item, idx) => {
      const m = item.metadata || {}
      sections.push(
        [
          `[${idx + 1}] Name: ${m.name || m.title || item.name || 'Untitled'}`,
          `    Algorithm ID: ${m.algorithm_id || item.id}`,
          `    Domain: ${m.domain || 'Unknown'}`,
          m.category ? `    Category: ${m.category}` : '',
          m.complexity ? `    Complexity: ${m.complexity}` : '',
          m.problem_types ? `    Problem Types: ${m.problem_types}` : '',
          m.recommended_applications ? `    Recommended Applications: ${m.recommended_applications}` : '',
          item.content ? `    Details: ${item.content.trim().slice(0, 450)}` : '',
        ]
          .filter(Boolean)
          .join('\n')
      )
    })
  } else {
    sections.push('No algorithms retrieved from knowledge base.')
  }

  sections.push('\n### 4. RETRIEVED SIMILAR PROJECTS')
  if (knowledge.similar_projects.length) {
    knowledge.similar_projects.forEach((item, idx) => {
      const m = item.metadata || {}
      sections.push(
        [
          `[${idx + 1}] Title: ${m.title || item.title || 'Untitled'}`,
          `    Project ID: ${m.project_id || item.id}`,
          `    Domain: ${m.domain || 'Unknown'}`,
          `    Difficulty: ${m.difficulty || 'N/A'}`,
          item.content ? `    Details: ${item.content.trim().slice(0, 450)}` : '',
        ]
          .filter(Boolean)
          .join('\n')
      )
    })
  } else {
    sections.push('No similar projects retrieved from knowledge base.')
  }

  return sections.join('\n')
}

export function buildAnalysisPrompt(title: string, description: string, domain: string, context: string): string {
  return `You are an expert AI Innovation Mentor for university engineering students.
Analyze the student's project idea using the retrieved knowledge base evidence below.

STUDENT PROJECT PROPOSAL
Title: ${title}
Description: ${description}
Domain: ${domain}

RETRIEVED KNOWLEDGE BASE EVIDENCE
${context}

STRICT GROUNDING & EVIDENCE RULES
1. Use the retrieved knowledge base records above as your primary evidence.
2. Do NOT invent fictional research papers, authors, citations, datasets, or URLs.
3. For "recommended_algorithms", select STRICTLY from RETRIEVED ALGORITHMS above using exact names and IDs.
4. For "recommended_technologies", recommend concrete tools justified by the task and selected algorithms; tag source as "implementation_reasoning".
5. For "research_guidance", only cite papers appearing in RETRIEVED RESEARCH PAPERS above.
6. Return ONLY valid JSON matching the exact schema below (no markdown fences).

REQUIRED JSON OUTPUT FORMAT
{
  "domain": "${domain}",
  "feasibility_score": 85,
  "project_summary": "Comprehensive technical summary of the project proposal and scope",
  "innovation_highlights": ["Highlight 1", "Highlight 2"],
  "recommended_models": ["Exact Algorithm Name"],
  "recommended_algorithms": [
    {
      "name": "Exact Algorithm Name from RETRIEVED ALGORITHMS",
      "algorithm_id": "Exact Algorithm ID from retrieved record",
      "domain": "Domain from retrieved record",
      "reason": "Specific technical justification",
      "task": "Target problem type",
      "complexity": "Complexity from record if available",
      "problem_types": ["Problem type 1"],
      "applications": ["Application 1"],
      "source": "knowledge_base"
    }
  ],
  "recommended_technologies": [
    {
      "name": "Technology name",
      "category": "Category",
      "purpose": "Role in system architecture",
      "reason": "Technical justification",
      "relationship_to_algorithm": "How this supports the algorithm",
      "source": "implementation_reasoning"
    }
  ],
  "recommendation_reasoning": {
    "task_type": "Primary task identified",
    "algorithm_rationale": "Why the selected algorithms fit",
    "technology_rationale": "Why these technologies are required"
  },
  "recommended_datasets": [
    {
      "name": "Dataset Title from retrieved knowledge",
      "reason": "Specific technical justification",
      "source": "Dataset source or identifier"
    }
  ],
  "research_guidance": [
    {
      "paper": "Exact Paper Title from retrieved research papers",
      "relevance": "How this paper guides architecture or evaluation",
      "url": "Exact URL if available"
    }
  ],
  "risk_analysis": ["Risk 1", "Risk 2"],
  "improvements": ["Improvement 1", "Improvement 2"],
  "final_recommendation": "Decisive mentor recommendation on execution",
  "status": "ready"
}`
}

export function validateAndEnrichTraceability(
  rawAnalysis: Record<string, any>,
  knowledge: KnowledgeBundle,
  canonicalDomain: string
) {
  const analysis: Record<string, any> = { ...rawAnalysis, domain: canonicalDomain, status: 'ready' }

  const paperLookup = new Map<string, RetrievedItem>()
  for (const p of knowledge.relevant_papers) {
    const key = String(p.metadata?.title || p.title || '').trim().toLowerCase()
    if (key) paperLookup.set(key, p)
  }

  const datasetLookup = new Map<string, RetrievedItem>()
  for (const d of knowledge.relevant_datasets) {
    const key = String(d.metadata?.title || d.metadata?.name || d.name || '').trim().toLowerCase()
    if (key) datasetLookup.set(key, d)
  }

  const algoLookup = new Map<string, RetrievedItem>()
  for (const a of knowledge.recommended_algorithms) {
    const key = String(a.metadata?.name || a.name || '').trim().toLowerCase()
    if (key) algoLookup.set(key, a)
  }

  // Clamp numeric feasibility score safely if supplied by LLM
  if (typeof analysis.feasibility_score === 'number' && Number.isFinite(analysis.feasibility_score)) {
    analysis.feasibility_score = Math.round(Math.max(0, Math.min(100, analysis.feasibility_score)))
  } else {
    delete analysis.feasibility_score
  }

  // Papers
  if (!knowledge.relevant_papers.length) {
    analysis.research_guidance = []
  } else {
    const rawGuidance = Array.isArray(analysis.research_guidance) ? analysis.research_guidance : []
    analysis.research_guidance = rawGuidance
      .filter((e: any) => e && typeof e === 'object')
      .map((e: any) => {
        const matched = paperLookup.get(String(e.paper || '').trim().toLowerCase())
        if (!matched) return null
        return {
          ...e,
          url: sanitizeExternalUrl(matched.metadata?.url || e.url),
          paper_id: matched.metadata?.paper_id || matched.id,
          year: matched.metadata?.year || '',
          domain: matched.metadata?.domain || canonicalDomain,
          type: 'paper',
        }
      })
      .filter(Boolean)
  }

  // Datasets
  const rawDatasets = Array.isArray(analysis.recommended_datasets) ? analysis.recommended_datasets : []
  let enrichedDatasets = rawDatasets
    .filter((e: any) => e && typeof e === 'object')
    .map((e: any) => {
      const matched = datasetLookup.get(String(e.name || '').trim().toLowerCase())
      if (matched) {
        return {
          ...e,
          dataset_id: matched.metadata?.dataset_id || matched.id,
          task: matched.metadata?.task || '',
          domain: matched.metadata?.domain || canonicalDomain,
          url: sanitizeExternalUrl(matched.metadata?.url || e.url || matched.metadata?.source),
          type: 'dataset',
          source_type: 'knowledge_base',
        }
      }
      return { ...e, url: sanitizeExternalUrl(e.url), source_type: 'general_recommendation', source: e.source || 'general_recommendation' }
    })
  if (!enrichedDatasets.length && knowledge.relevant_datasets.length) {
    enrichedDatasets = knowledge.relevant_datasets.slice(0, 3).map((d) => ({
      name: d.metadata?.title || d.metadata?.name || d.name || 'Dataset',
      dataset_id: d.metadata?.dataset_id || d.id,
      domain: d.metadata?.domain || canonicalDomain,
      task: d.metadata?.task || '',
      url: sanitizeExternalUrl(d.metadata?.url || d.url),
      reason: `Top-ranked dataset retrieved from knowledge base for ${canonicalDomain}.`,
      type: 'dataset',
      source_type: 'knowledge_base',
    }))
  }
  analysis.recommended_datasets = enrichedDatasets

  // Algorithms
  const rawAlgos = Array.isArray(analysis.recommended_algorithms) ? analysis.recommended_algorithms : []
  let enrichedAlgos: any[] = []
  if (!knowledge.recommended_algorithms.length) {
    enrichedAlgos = rawAlgos.map((entry: any) =>
      typeof entry === 'string'
        ? { name: entry, algorithm_id: null, domain: canonicalDomain, reason: `Baseline algorithm for ${canonicalDomain}`, source: 'general_recommendation' }
        : { ...entry, algorithm_id: null, source: 'general_recommendation' }
    )
  } else {
    for (const rawEntry of rawAlgos) {
      const entry = typeof rawEntry === 'string' ? { name: rawEntry } : { ...rawEntry }
      if (!entry || !entry.name) continue
      const matched = algoLookup.get(String(entry.name).trim().toLowerCase())
      if (matched) {
        enrichedAlgos.push({
          ...entry,
          name: matched.metadata?.name || matched.name,
          algorithm_id: matched.metadata?.algorithm_id || matched.id,
          domain: matched.metadata?.domain || canonicalDomain,
          complexity: matched.metadata?.complexity || entry.complexity || '',
          source: 'knowledge_base',
          reason: entry.reason || `Domain-matched algorithm retrieved from knowledge base for ${canonicalDomain} tasks.`,
          problem_types: entry.problem_types || (matched.metadata?.problem_types ? [matched.metadata.problem_types] : []),
          applications: entry.applications || (matched.metadata?.recommended_applications ? [matched.metadata.recommended_applications] : []),
        })
      } else {
        enrichedAlgos.push({ ...entry, algorithm_id: null, source: 'general_recommendation' })
      }
    }
    if (!enrichedAlgos.length) {
      enrichedAlgos = knowledge.recommended_algorithms.slice(0, 3).map((m) => ({
        name: m.metadata?.name || m.name || 'Algorithm',
        algorithm_id: m.metadata?.algorithm_id || m.id,
        domain: m.metadata?.domain || canonicalDomain,
        reason: `Top-ranked algorithm retrieved from knowledge base for ${canonicalDomain}.`,
        complexity: m.metadata?.complexity || '',
        problem_types: m.metadata?.problem_types ? [m.metadata.problem_types] : [],
        applications: m.metadata?.recommended_applications ? [m.metadata.recommended_applications] : [],
        source: 'knowledge_base',
      }))
    }
  }

  analysis.recommended_algorithms = enrichedAlgos
  analysis.recommended_models = enrichedAlgos.map((a) => a.name).filter(Boolean)

  // Technologies
  const rawTechs = Array.isArray(analysis.recommended_technologies) ? analysis.recommended_technologies : []
  let enrichedTechs = rawTechs
    .map((t: any) => (typeof t === 'string' ? { name: t } : t))
    .filter((t: any) => t && t.name)
    .map((t: any) => ({
      name: t.name,
      category: t.category || 'General Tool',
      purpose: t.purpose || `Implementation for ${canonicalDomain}`,
      reason: t.reason || `Selected to implement ${canonicalDomain} models efficiently.`,
      relationship_to_algorithm: t.relationship_to_algorithm || 'Enables model training, inference, or data processing',
      source: t.source === 'knowledge_base' ? 'knowledge_base' : 'implementation_reasoning',
    }))

  if (!enrichedTechs.length) {
    enrichedTechs = generateDomainTechnologies(canonicalDomain, enrichedAlgos)
  }
  analysis.recommended_technologies = enrichedTechs

  if (!analysis.recommendation_reasoning || !analysis.recommendation_reasoning.task_type) {
    analysis.recommendation_reasoning = {
      task_type: `Engineering problem in ${canonicalDomain}`,
      algorithm_rationale: `Selected algorithms (${enrichedAlgos.slice(0, 2).map((a) => a.name).join(', ')}) address core modeling requirements.`,
      technology_rationale: `Technologies (${enrichedTechs.slice(0, 3).map((t) => t.name).join(', ')}) provide the runtime environment.`,
    }
  }

  return analysis
}

export async function runGroundedAnalysis(params: {
  title: string
  description: string
  domain: string
  knowledge: KnowledgeBundle
}) {
  const context = buildKnowledgeContext(params.knowledge)
  const prompt = buildAnalysisPrompt(params.title, params.description, params.domain, context)
  const rawText = await generateWithGemini(prompt)
  const parsed = parseGeminiJson(rawText)
  return validateAndEnrichTraceability(parsed, params.knowledge, params.domain)
}
