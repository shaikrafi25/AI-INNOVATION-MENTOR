import path from 'node:path'
import {
  type ApprovedResourceRecord,
  addApprovedResource,
  checkDuplicateResource,
  getApprovedResources,
} from './knowledgeStore.ts'

export type ResourceType =
  | 'paper'
  | 'dataset'
  | 'algorithm'
  | 'technology'
  | 'repository'
  | 'documentation'

const ALLOWED_FILE_EXTENSIONS = new Set(['.pdf', '.csv', '.json', '.xlsx', '.xls'])
const MAX_UPLOAD_BYTES = 5 * 1024 * 1024 // 5 MB

function isPrivateOrLoopbackHost(hostname: string): boolean {
  const h = hostname.toLowerCase()
  if (h === 'localhost' || h === '127.0.0.1' || h === '::1' || h.endsWith('.local')) return true
  const ipv4 = h.match(/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/)
  if (!ipv4) return false
  const [a, b] = [Number(ipv4[1]), Number(ipv4[2])]
  if (a === 10 || a === 127 || a === 0) return true
  if (a === 169 && b === 254) return true
  if (a === 172 && b >= 16 && b <= 31) return true
  if (a === 192 && b === 168) return true
  return false
}

export function validateExternalResourceUrl(rawUrl?: string | null): {
  valid: boolean
  normalized?: string
  reason?: string
} {
  if (!rawUrl || typeof rawUrl !== 'string' || !rawUrl.trim()) {
    return { valid: true }
  }
  const trimmed = rawUrl.trim()
  try {
    const parsed = new URL(trimmed)
    if (parsed.protocol !== 'http:' && parsed.protocol !== 'https:') {
      return { valid: false, reason: 'Only http:// and https:// URLs are permitted.' }
    }
    if (isPrivateOrLoopbackHost(parsed.hostname)) {
      return { valid: false, reason: 'Local or private network URLs are not allowed.' }
    }
    return { valid: true, normalized: parsed.toString() }
  } catch {
    return { valid: false, reason: 'URL format is invalid.' }
  }
}

function destinationCollectionFor(type: ResourceType): ApprovedResourceRecord['collection'] {
  if (type === 'paper') return 'papers'
  if (type === 'dataset') return 'datasets'
  if (type === 'algorithm') return 'algorithms'
  if (type === 'technology') return 'technologies'
  return 'projects'
}

function getQuantityPlan(complexityLevel: string) {
  const level = (complexityLevel || 'Moderate').toLowerCase()
  if (level.includes('very high')) {
    return [
      { category: 'Research papers', recommended_quantity: '8–12', min: 8, max: 12, priority: 'Essential' },
      { category: 'Datasets', recommended_quantity: '4–6', min: 4, max: 6, priority: 'Essential' },
      { category: 'Algorithms', recommended_quantity: '6–8', min: 6, max: 8, priority: 'Essential' },
      { category: 'Technologies', recommended_quantity: '6–9', min: 6, max: 9, priority: 'Essential' },
      { category: 'Additional tools', recommended_quantity: '4–6', min: 4, max: 6, priority: 'Project dependent' },
    ]
  }
  if (level.includes('high')) {
    return [
      { category: 'Research papers', recommended_quantity: '6–10', min: 6, max: 10, priority: 'Essential' },
      { category: 'Datasets', recommended_quantity: '3–5', min: 3, max: 5, priority: 'Essential' },
      { category: 'Algorithms', recommended_quantity: '5–8', min: 5, max: 8, priority: 'Essential' },
      { category: 'Technologies', recommended_quantity: '5–8', min: 5, max: 8, priority: 'Essential' },
      { category: 'Additional tools', recommended_quantity: '3–5', min: 3, max: 5, priority: 'Project dependent' },
    ]
  }
  return [
    { category: 'Research papers', recommended_quantity: '5–7', min: 5, max: 7, priority: 'Essential' },
    { category: 'Datasets', recommended_quantity: '2–4', min: 2, max: 4, priority: 'Essential' },
    { category: 'Algorithms', recommended_quantity: '4–6', min: 4, max: 6, priority: 'Essential' },
    { category: 'Technologies', recommended_quantity: '4–6', min: 4, max: 6, priority: 'Essential' },
    { category: 'Additional tools', recommended_quantity: '2–4', min: 2, max: 4, priority: 'Project dependent' },
  ]
}

function getDomainAdditionalResources(domain: string) {
  const norm = domain.toLowerCase()
  if (norm.includes('vision') || norm.includes('agri')) {
    return [
      {
        name: 'Pretrained Vision Backbones',
        category: 'Pretrained Models',
        purpose: 'Transfer learning checkpoints (e.g., ResNet / EfficientNet / MobileNet families) for faster convergence.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
      {
        name: 'Grad-CAM / Saliency Visualization',
        category: 'Evaluation & Explainability',
        purpose: 'Inspect image regions driving model predictions and diagnose background bias.',
        priority: 'Recommended',
        source: 'implementation_reasoning',
      },
      {
        name: 'GPU Runtime (8GB+ VRAM recommended)',
        category: 'Hardware Requirement',
        purpose: 'Accelerates image augmentation, batch training, and evaluation loops.',
        priority: 'Project dependent',
        source: 'implementation_reasoning',
      },
      {
        name: 'Macro F1, Confusion Matrix & Top-1 Accuracy',
        category: 'Evaluation Metrics',
        purpose: 'Measures per-class error profiles and handles class imbalance across labels.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
    ]
  }
  if (norm.includes('rag') || norm.includes('llm') || norm.includes('nlp') || norm.includes('generative')) {
    return [
      {
        name: 'Persistent Vector Store (ChromaDB / FAISS)',
        category: 'Vector Database',
        purpose: 'Stores document chunk embeddings for low-latency semantic similarity retrieval.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
      {
        name: 'Embedding Model API or Local Checkpoint',
        category: 'Pretrained Models',
        purpose: 'Converts documents and user queries into dense vector representations.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
      {
        name: 'Retrieval Recall@k & Faithfulness Metrics',
        category: 'Evaluation Metrics',
        purpose: 'Separately scores retrieval quality and groundedness to catch hallucinations.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
      {
        name: 'Document Parsing & Chunking Toolkit',
        category: 'Implementation Tools',
        purpose: 'Extracts clean text from PDF/Markdown/HTML corpora with citation metadata intact.',
        priority: 'Recommended',
        source: 'implementation_reasoning',
      },
    ]
  }
  if (norm.includes('health') || norm.includes('medical')) {
    return [
      {
        name: 'Sensitivity, Specificity & ROC-AUC Suite',
        category: 'Evaluation Metrics',
        purpose: 'Tracks clinical false-negative rates and decision-threshold calibration.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
      {
        name: 'SHAP / Feature Attribution Tools',
        category: 'Explainability',
        purpose: 'Provides clinician-auditable explanations for individual risk predictions.',
        priority: 'Recommended',
        source: 'implementation_reasoning',
      },
      {
        name: 'De-identification & Privacy Checklist',
        category: 'Governance & Licensing',
        purpose: 'Verifies anonymized clinical data handling and dataset usage restrictions.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
      {
        name: 'Patient-Level Cross-Validation Pipeline',
        category: 'Benchmark Methodology',
        purpose: 'Prevents the same patient record from leaking across train and test folds.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
    ]
  }
  if (norm.includes('cyber') || norm.includes('security')) {
    return [
      {
        name: 'Precision-Recall AUC & False-Positive Rate',
        category: 'Evaluation Metrics',
        purpose: 'Handles severe class imbalance common in intrusion and anomaly detection.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
      {
        name: 'Packet / Log Feature Extraction Scripts',
        category: 'Implementation Tools',
        purpose: 'Normalizes network flow telemetry and timestamps into ML-ready vectors.',
        priority: 'Essential',
        source: 'implementation_reasoning',
      },
      {
        name: 'Isolated Sandbox / Replay Environment',
        category: 'Simulation Environment',
        purpose: 'Tests detection rules safely against replayed traces without affecting live hosts.',
        priority: 'Project dependent',
        source: 'implementation_reasoning',
      },
    ]
  }
  return [
    {
      name: 'Precision, Recall, F1 & Baseline Benchmark',
      category: 'Evaluation Metrics',
      purpose: 'Establishes reproducible comparisons between simple baselines and primary models.',
      priority: 'Essential',
      source: 'implementation_reasoning',
    },
    {
      name: 'Git Repository & Dependency Lockfile',
      category: 'Implementation Tools',
      purpose: 'Ensures reproducible experiments, code review, and version-pinned dependencies.',
      priority: 'Essential',
      source: 'implementation_reasoning',
    },
    {
      name: 'Experiment Tracking & Holdout Test Suite',
      category: 'Technical Documentation',
      purpose: 'Logs hyperparameters, dataset splits, and evaluation curves for auditing.',
      priority: 'Recommended',
      source: 'implementation_reasoning',
    },
  ]
}

export function buildResourceRequirementReport(projectData: any) {
  const title = String(projectData?.title || 'Untitled Project')
  const domain = String(projectData?.domain || projectData?.detected_domain || 'General AI')
  const complexityLevel = String(projectData?.complexity?.level || 'Moderate')
  const complexityScore = Number(projectData?.complexity?.score ?? 50)
  const summaryTable = getQuantityPlan(complexityLevel)

  const papers = (Array.isArray(projectData?.papers) ? projectData.papers : []).map((p: any) => ({
    title: p?.title || 'Untitled Paper',
    paper_id: p?.paper_id || p?.id || '',
    authors: Array.isArray(p?.authors) ? p.authors.join(', ') : p?.authors || 'Not specified in index',
    year: p?.year || 'Not specified in index',
    venue: p?.metadata?.venue || p?.metadata?.journal || 'Verify on official source',
    doi: p?.metadata?.doi || 'Not specified in index',
    url: p?.url || '',
    domain: p?.domain || domain,
    relevance: p?.summary || p?.abstract || 'Retrieved from curated knowledge base.',
    source: 'knowledge_base',
  }))

  const datasets = (Array.isArray(projectData?.datasets) ? projectData.datasets : []).map((d: any, idx: number) => ({
    name: d?.name || d?.title || 'Dataset',
    dataset_id: d?.dataset_id || d?.id || '',
    url: d?.source_url || d?.url || '',
    organization: d?.metadata?.source || 'Verify on official source',
    size: d?.metadata?.size || 'Not specified in index',
    format: d?.metadata?.format || 'Not specified in index',
    record_count: d?.metadata?.num_records || 'Not specified in index',
    labels: d?.metadata?.labels || d?.task || 'Not specified in index',
    license: d?.metadata?.license || 'Verify licensing before redistribution',
    task: d?.task || 'General',
    priority: idx < 2 ? 'Essential' : 'Optional',
    suitability: d?.description || 'Retrieved from curated knowledge base for this domain.',
    source: 'knowledge_base',
  }))

  const algorithms = (Array.isArray(projectData?.algorithms) ? projectData.algorithms : []).map((a: any) => ({
    name: a?.name || 'Algorithm',
    algorithm_id: a?.algorithm_id || a?.id || '',
    category: a?.category || 'Machine Learning',
    complexity: a?.complexity || 'Not specified in index',
    problem_types: a?.problem_types || '',
    application: a?.applications || a?.rationale || a?.reason || `Applicable to ${domain} modeling tasks.`,
    source: a?.source || 'knowledge_base',
  }))

  const technologies = (Array.isArray(projectData?.technologies) ? projectData.technologies : []).map((t: any) => ({
    name: t?.name || 'Technology',
    category: t?.category || 'Framework',
    purpose: t?.purpose || t?.reason || '',
    relationship_to_algorithm: t?.relationship_to_algorithm || '',
    source: t?.source || 'implementation_reasoning',
  }))

  const additionalResources = getDomainAdditionalResources(domain)
  const approvedForSystem = getApprovedResources()

  return {
    project_title: title,
    domain,
    complexity_level: complexityLevel,
    complexity_score: complexityScore,
    summary_table: summaryTable,
    recommended_counts: {
      papers: papers.length,
      datasets: datasets.length,
      algorithms: algorithms.length,
      technologies: technologies.length,
      additional_tools: additionalResources.length,
      total: papers.length + datasets.length + algorithms.length + technologies.length + additionalResources.length,
    },
    missing_gaps: [
      ...(papers.length < 5 ? [`${5 - papers.length} additional peer-reviewed / IEEE research paper(s) recommended.`] : []),
      ...(datasets.length < 3 ? [`${3 - datasets.length} additional verified benchmark dataset(s) recommended.`] : []),
      ...(papers.some((p: any) => !p.url) ? ['Some indexed papers are missing direct official source URLs / DOIs.'] : []),
      ...(datasets.some((d: any) => !d.url) ? ['Some indexed datasets are missing direct download URLs or license metadata.'] : []),
    ],
    papers,
    datasets,
    algorithms,
    technologies,
    additional_resources: additionalResources,
    approved_resources_count: approvedForSystem.length,
    prompt_question: 'Which of these resources would you like to provide or add to your project?',
    supported_inputs: [
      'PDF research papers (metadata & local reference check)',
      'CSV, JSON, or Excel datasets (schema & header validation)',
      'Official dataset URLs (Kaggle, UCI, Hugging Face, institutional portals)',
      'GitHub repository URLs',
      'Technical documentation URLs',
      'Direct DOI / IEEE Xplore metadata entries',
    ],
  }
}

export interface ResourceSubmissionInput {
  resource_type?: unknown
  title?: unknown
  url?: unknown
  doi?: unknown
  authors?: unknown
  year?: unknown
  domain?: unknown
  license?: unknown
  description?: unknown
  filename?: unknown
  file_size_bytes?: unknown
  row_count?: unknown
  columns?: unknown
  project_title?: unknown
  project_description?: unknown
}

export interface ResourceValidationResult {
  validation_status: 'verified_ready' | 'duplicate' | 'needs_review' | 'rejected'
  can_approve: boolean
  requires_explicit_approval: true
  normalized: {
    resource_type: ResourceType
    collection: ApprovedResourceRecord['collection']
    title: string
    domain: string
    url: string
    doi: string
    authors: string
    year: string
    license: string
    description: string
    filename: string
    file_size_bytes?: number
    format: string
    row_count?: number
    columns: string[]
    project_title: string
  }
  checks: Array<{ check: string; status: 'pass' | 'warn' | 'fail'; detail: string }>
  duplicate_check: { isDuplicate: boolean; matchReason?: string; existingId?: string; existingTitle?: string }
  missing_fields: string[]
  relevance_score: number
  licensing_note: string
}

export function validateCandidateResource(input: ResourceSubmissionInput): ResourceValidationResult {
  const validTypes: ResourceType[] = ['paper', 'dataset', 'algorithm', 'technology', 'repository', 'documentation']
  const rawType = String(input?.resource_type || '').trim().toLowerCase() as ResourceType
  const resourceType: ResourceType = validTypes.includes(rawType) ? rawType : 'paper'

  const title = typeof input?.title === 'string' ? input.title.trim().slice(0, 300) : ''
  const domain = typeof input?.domain === 'string' && input.domain.trim() ? input.domain.trim().slice(0, 100) : 'General AI'
  const rawUrl = typeof input?.url === 'string' ? input.url.trim().slice(0, 1000) : ''
  const doi = typeof input?.doi === 'string' ? input.doi.trim().slice(0, 150) : ''
  const authors = typeof input?.authors === 'string' ? input.authors.trim().slice(0, 400) : ''
  const year = input?.year !== undefined && input?.year !== null ? String(input.year).trim().slice(0, 10) : ''
  const license = typeof input?.license === 'string' ? input.license.trim().slice(0, 120) : ''
  const description = typeof input?.description === 'string' ? input.description.trim().slice(0, 2000) : ''
  const rawFilename = typeof input?.filename === 'string' ? path.basename(input.filename.trim()).slice(0, 180) : ''
  const fileSizeBytes =
    typeof input?.file_size_bytes === 'number' && Number.isFinite(input.file_size_bytes) && input.file_size_bytes >= 0
      ? Math.round(input.file_size_bytes)
      : undefined
  const rowCount =
    typeof input?.row_count === 'number' && Number.isFinite(input.row_count) && input.row_count >= 0
      ? Math.round(input.row_count)
      : undefined
  const columns = Array.isArray(input?.columns)
    ? input.columns.map((c) => String(c || '').trim()).filter(Boolean).slice(0, 40)
    : []
  const projectTitle = typeof input?.project_title === 'string' ? input.project_title.trim().slice(0, 200) : ''
  const projectDesc = typeof input?.project_description === 'string' ? input.project_description.trim().slice(0, 2000) : ''

  const checks: ResourceValidationResult['checks'] = []
  let hasFail = false
  let hasWarn = false

  // 1. Title check
  if (!title || title.length < 3) {
    checks.push({ check: 'Title / identifier', status: 'fail', detail: 'Please provide a descriptive title (at least 3 characters).' })
    hasFail = true
  } else {
    checks.push({ check: 'Title / identifier', status: 'pass', detail: `Title provided: "${title}".` })
  }

  // 2. Source URL / File check
  const urlCheck = validateExternalResourceUrl(rawUrl)
  const ext = rawFilename ? path.extname(rawFilename).toLowerCase() : ''
  if (rawUrl && !urlCheck.valid) {
    checks.push({ check: 'URL safety & format', status: 'fail', detail: urlCheck.reason || 'Invalid URL.' })
    hasFail = true
  } else if (urlCheck.normalized) {
    checks.push({ check: 'URL safety & format', status: 'pass', detail: 'Valid http(s) URL. Not fetched automatically.' })
  }

  if (rawFilename) {
    if (!ALLOWED_FILE_EXTENSIONS.has(ext)) {
      checks.push({ check: 'File type', status: 'fail', detail: `Unsupported extension '${ext}'. Allowed: .pdf, .csv, .json, .xlsx, .xls.` })
      hasFail = true
    } else if (fileSizeBytes !== undefined && fileSizeBytes > MAX_UPLOAD_BYTES) {
      checks.push({ check: 'File size', status: 'fail', detail: `File exceeds ${MAX_UPLOAD_BYTES / (1024 * 1024)} MB inspection limit.` })
      hasFail = true
    } else {
      checks.push({ check: 'File metadata', status: 'pass', detail: `Accepted ${ext.toUpperCase()} file metadata (${rawFilename}).` })
    }
  }

  if (!rawUrl && !rawFilename && !doi && resourceType !== 'algorithm' && resourceType !== 'technology') {
    checks.push({
      check: 'Authenticity source',
      status: 'warn',
      detail: 'No official URL, DOI, or uploaded file provided. Verify authenticity before indexing.',
    })
    hasWarn = true
  }

  // 3. Dataset structure check
  if (resourceType === 'dataset' && (ext === '.csv' || ext === '.json')) {
    if (columns.length > 0 || (rowCount !== undefined && rowCount > 0)) {
      checks.push({
        check: 'Dataset structure',
        status: 'pass',
        detail: `Detected ${columns.length} field(s)${rowCount !== undefined ? ` across ${rowCount} row(s)/record(s)` : ''}.`,
      })
    } else {
      checks.push({
        check: 'Dataset structure',
        status: 'warn',
        detail: 'No schema columns/row count parsed yet; inspect file contents before training.',
      })
      hasWarn = true
    }
  }

  // 4. Duplicate check against KB (616 records) + approved additions
  const dup = title
    ? checkDuplicateResource({ title, url: urlCheck.normalized || rawUrl, doi, resource_type: resourceType })
    : { isDuplicate: false }
  if (dup.isDuplicate) {
    checks.push({
      check: 'Duplicate check',
      status: 'fail',
      detail: `${dup.matchReason}: "${dup.existingTitle || dup.existingId}" (${dup.existingId}).`,
    })
  } else {
    checks.push({ check: 'Duplicate check', status: 'pass', detail: 'No matching title, URL, or DOI found in index.' })
  }

  // 5. Relevance check against project context
  const projectTokens = new Set(
    `${projectTitle} ${projectDesc} ${domain}`
      .toLowerCase()
      .replace(/[^a-z0-9\s]/g, ' ')
      .split(/\s+/)
      .filter((w) => w.length >= 4)
  )
  const candTokens = `${title} ${description} ${columns.join(' ')}`
    .toLowerCase()
    .replace(/[^a-z0-9\s]/g, ' ')
    .split(/\s+/)
    .filter((w) => w.length >= 4)
  let matches = 0
  const matchedSet = new Set<string>()
  for (const tok of candTokens) {
    if (projectTokens.has(tok) && !matchedSet.has(tok)) {
      matchedSet.add(tok)
      matches++
    }
  }
  const relevanceScore = projectTokens.size === 0 ? 0.5 : Number(Math.min(1, matches / Math.min(5, projectTokens.size)).toFixed(2))
  if (relevanceScore >= 0.2 || !projectTitle) {
    checks.push({ check: 'Project relevance', status: 'pass', detail: `Keyword overlap score: ${(relevanceScore * 100).toFixed(0)}%.` })
  } else {
    checks.push({ check: 'Project relevance', status: 'warn', detail: 'Low keyword overlap with project description; confirm relevance.' })
    hasWarn = true
  }

  // 6. Missing metadata & license note
  const missingFields: string[] = []
  if (!description) missingFields.push('description')
  if (!license && (resourceType === 'dataset' || resourceType === 'paper' || resourceType === 'repository')) {
    missingFields.push('license')
  }
  if (resourceType === 'paper') {
    if (!authors) missingFields.push('authors')
    if (!year) missingFields.push('year')
    if (!doi) missingFields.push('doi')
  }
  if (missingFields.length > 0) {
    checks.push({
      check: 'Metadata completeness',
      status: 'warn',
      detail: `Missing optional fields: ${missingFields.join(', ')}.`,
    })
    hasWarn = true
  } else {
    checks.push({ check: 'Metadata completeness', status: 'pass', detail: 'All core metadata fields supplied.' })
  }

  const licensingNote = license
    ? `Declared license: ${license}. Confirm terms permit your intended academic/commercial use.`
    : 'License not declared. Verify access terms and never bypass paywalls or IEEE authentication.'

  const validationStatus: ResourceValidationResult['validation_status'] = dup.isDuplicate
    ? 'duplicate'
    : hasFail
      ? 'rejected'
      : hasWarn
        ? 'needs_review'
        : 'verified_ready'

  const collection = destinationCollectionFor(resourceType)
  return {
    validation_status: validationStatus,
    can_approve: !dup.isDuplicate && !hasFail,
    requires_explicit_approval: true,
    normalized: {
      resource_type: resourceType,
      collection,
      title,
      domain,
      url: urlCheck.normalized || '',
      doi,
      authors,
      year,
      license,
      description,
      filename: rawFilename,
      file_size_bytes: fileSizeBytes,
      format: ext ? ext.replace('.', '').toUpperCase() : rawUrl ? 'URL' : 'Metadata',
      row_count: rowCount,
      columns,
      project_title: projectTitle,
    },
    checks,
    duplicate_check: dup,
    missing_fields: missingFields,
    relevance_score: relevanceScore,
    licensing_note: licensingNote,
  }
}

export function approveAndIndexResource(input: ResourceSubmissionInput & { explicit_approval?: boolean }) {
  if (input.explicit_approval !== true) {
    const err = new Error('Explicit user approval (explicit_approval: true) is required before indexing any resource.')
    ;(err as any).statusCode = 400
    throw err
  }

  const validation = validateCandidateResource(input)
  if (validation.duplicate_check.isDuplicate) {
    const err = new Error(`Duplicate resource cannot be added: ${validation.duplicate_check.matchReason}.`)
    ;(err as any).statusCode = 409
    throw err
  }
  if (!validation.can_approve) {
    const failed = validation.checks.filter((c) => c.status === 'fail').map((c) => c.detail).join(' ')
    const err = new Error(`Resource failed validation and cannot be indexed: ${failed}`)
    ;(err as any).statusCode = 400
    throw err
  }

  const { record, retrievalVerified } = addApprovedResource({
    resource_type: validation.normalized.resource_type,
    collection: validation.normalized.collection,
    title: validation.normalized.title,
    domain: validation.normalized.domain,
    url: validation.normalized.url || undefined,
    doi: validation.normalized.doi || undefined,
    authors: validation.normalized.authors || undefined,
    year: validation.normalized.year || undefined,
    license: validation.normalized.license || undefined,
    description: validation.normalized.description || undefined,
    filename: validation.normalized.filename || undefined,
    file_size_bytes: validation.normalized.file_size_bytes,
    format: validation.normalized.format,
    row_count: validation.normalized.row_count,
    columns: validation.normalized.columns.length ? validation.normalized.columns : undefined,
    project_title: validation.normalized.project_title || undefined,
  })

  return {
    record,
    retrieval_verified: retrievalVerified,
    validation,
  }
}
