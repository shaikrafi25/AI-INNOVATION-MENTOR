import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { getDomainFilter } from './domainTaxonomy.ts'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const DATA_DIR = path.resolve(__dirname, '../data/organized_knowledge')
const APPROVED_FILE = path.resolve(__dirname, '../data/approved_resources.json')

export interface ApprovedResourceRecord {
  id: string
  resource_type: 'paper' | 'dataset' | 'algorithm' | 'technology' | 'repository' | 'documentation'
  collection: 'papers' | 'datasets' | 'algorithms' | 'technologies' | 'projects'
  title: string
  domain: string
  url?: string
  doi?: string
  authors?: string
  year?: string | number
  license?: string
  description?: string
  filename?: string
  file_size_bytes?: number
  format?: string
  row_count?: number
  columns?: string[]
  project_title?: string
  approved_at: string
  source: 'user_approved'
}

interface RawRecord {
  id: string
  type: string
  title?: string
  year?: string | number
  domain?: string
  url?: string
  authors?: string
  abstract?: string
  original_metadata?: Record<string, any>
  original_document?: string
}

export interface RetrievedItem {
  id: string
  metadata: Record<string, any>
  content: string
  distance: number
  relevance_score?: number
  name?: string
  title?: string
  paper_id?: string
  dataset_id?: string
  algorithm_id?: string
  domain?: string
  year?: string | number
  url?: string
  source_url?: string
  authors?: string
  summary?: string
  description?: string
  task?: string
  category?: string
  complexity?: string
  problem_types?: string
  applications?: string
  source?: string
}

const STOPWORDS = new Set([
  'the', 'and', 'for', 'with', 'that', 'this', 'from', 'are', 'was', 'were',
  'will', 'have', 'has', 'had', 'not', 'but', 'can', 'using', 'used', 'into',
  'our', 'their', 'about', 'more', 'also', 'such', 'which', 'than', 'then',
  'when', 'what', 'where', 'how', 'all', 'any', 'each', 'project', 'system',
  'title', 'description', 'domain', 'find', 'similar', 'suitable', 'relevant',
])

function tokenize(text: string): string[] {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9\s-]/g, ' ')
    .split(/\s+/)
    .filter((w) => w.length >= 2 && !STOPWORDS.has(w))
}

function parseDocField(doc: string, fieldName: string): string {
  const regex = new RegExp(`^${fieldName}:\\s*(.+)$`, 'im')
  const match = doc.match(regex)
  return match ? match[1].trim() : ''
}

function normalizeRecord(raw: RawRecord, categoryType: 'paper' | 'dataset' | 'algorithm' | 'project'): RetrievedItem {
  const meta: Record<string, any> = { ...raw.original_metadata }
  const doc = raw.original_document || ''

  const title = raw.title && raw.title !== 'Untitled' ? raw.title : meta.title || meta.name || ''
  const domain = raw.domain || meta.domain || parseDocField(doc, 'Domain') || ''
  const year = raw.year || meta.year || ''
  const url = raw.url || meta.url || meta.source_url || parseDocField(doc, 'Source URL') || ''
  const authors = raw.authors || meta.authors || parseDocField(doc, 'Authors') || ''
  const abstract = raw.abstract || meta.abstract || parseDocField(doc, 'Abstract') || ''

  if (categoryType === 'algorithm') {
    const name = meta.name || title || parseDocField(doc, 'Algorithm Name') || 'Algorithm'
    meta.name = name
    meta.title = name
    meta.algorithm_id = meta.algorithm_id || raw.id
    meta.category = meta.category || parseDocField(doc, 'Category') || ''
    meta.complexity = meta.complexity || parseDocField(doc, 'Complexity') || ''
    meta.problem_types = meta.problem_types || parseDocField(doc, 'Problem Types') || ''
    meta.recommended_applications = meta.recommended_applications || parseDocField(doc, 'Recommended Applications') || ''
    if (!meta.domain && domain) meta.domain = domain
    return {
      id: raw.id,
      algorithm_id: meta.algorithm_id,
      name,
      title: name,
      domain: meta.domain || domain,
      category: meta.category,
      complexity: meta.complexity,
      problem_types: meta.problem_types,
      applications: meta.recommended_applications,
      source: 'knowledge_base',
      metadata: meta,
      content: doc,
      distance: 1,
    }
  }

  if (categoryType === 'dataset') {
    const name = title || meta.name || parseDocField(doc, 'Dataset Name') || 'Dataset'
    const description = meta.description || parseDocField(doc, 'Description') || abstract || ''
    const task = meta.task || parseDocField(doc, 'Task') || ''
    meta.name = name
    meta.title = name
    meta.dataset_id = meta.dataset_id || raw.id
    meta.domain = meta.domain || domain
    meta.task = task
    meta.description = description
    if (url) meta.url = url
    return {
      id: raw.id,
      dataset_id: meta.dataset_id,
      name,
      title: name,
      domain: meta.domain,
      task,
      url,
      source_url: url,
      description,
      metadata: meta,
      content: doc,
      distance: 1,
    }
  }

  if (categoryType === 'paper') {
    const paperTitle = title || parseDocField(doc, 'Title') || 'Untitled Paper'
    meta.title = paperTitle
    meta.paper_id = meta.paper_id || raw.id
    meta.domain = meta.domain || domain
    meta.year = year
    meta.url = url
    meta.authors = authors
    meta.abstract = abstract
    return {
      id: raw.id,
      paper_id: meta.paper_id,
      title: paperTitle,
      domain: meta.domain,
      year,
      url,
      authors,
      summary: abstract || doc.slice(0, 350),
      metadata: meta,
      content: doc,
      distance: 1,
    }
  }

  // project
  const projTitle = title || parseDocField(doc, 'Title') || 'Untitled Project'
  meta.title = projTitle
  meta.project_id = meta.project_id || raw.id
  meta.domain = meta.domain || domain
  meta.difficulty = meta.difficulty || parseDocField(doc, 'Difficulty') || ''
  return {
    id: raw.id,
    title: projTitle,
    domain: meta.domain,
    metadata: meta,
    content: doc,
    distance: 1,
  }
}

class IndexedCollection {
  items: RetrievedItem[]
  private tfMaps: Map<string, number>[] = []
  private idf: Map<string, number> = new Map()
  private norms: number[] = []

  constructor(items: RetrievedItem[]) {
    this.items = items
    const df = new Map<string, number>()

    for (const item of items) {
      const text = [
        item.title || '',
        item.name || '',
        item.domain || '',
        item.category || '',
        item.task || '',
        item.problem_types || '',
        item.applications || '',
        item.description || '',
        item.content || '',
      ].join(' ')
      const tokens = tokenize(text)
      const tf = new Map<string, number>()
      for (const tok of tokens) {
        tf.set(tok, (tf.get(tok) ?? 0) + 1)
      }
      this.tfMaps.push(tf)
      for (const tok of tf.keys()) {
        df.set(tok, (df.get(tok) ?? 0) + 1)
      }
    }

    const n = items.length || 1
    for (const [tok, count] of df.entries()) {
      this.idf.set(tok, Math.log((n + 1) / (count + 1)) + 1)
    }

    for (const tf of this.tfMaps) {
      let sumSq = 0
      for (const [tok, count] of tf.entries()) {
        const w = (1 + Math.log(count)) * (this.idf.get(tok) ?? 1)
        sumSq += w * w
      }
      this.norms.push(Math.sqrt(sumSq) || 1)
    }
  }

  search(query: string, nResults: number, domainFilter?: string[] | null): RetrievedItem[] {
    const qTokens = tokenize(query)
    const qTf = new Map<string, number>()
    for (const tok of qTokens) {
      qTf.set(tok, (qTf.get(tok) ?? 0) + 1)
    }

    let qNormSq = 0
    const qWeights = new Map<string, number>()
    for (const [tok, count] of qTf.entries()) {
      const w = (1 + Math.log(count)) * (this.idf.get(tok) ?? 1)
      qWeights.set(tok, w)
      qNormSq += w * w
    }
    const qNorm = Math.sqrt(qNormSq) || 1

    const normalizedFilter = domainFilter?.map((d) => d.toLowerCase()) ?? null

    const scored: Array<{ item: RetrievedItem; similarity: number }> = []
    for (let i = 0; i < this.items.length; i++) {
      const item = this.items[i]
      if (normalizedFilter && normalizedFilter.length > 0) {
        const itemDomain = String(item.metadata?.domain || item.domain || '').toLowerCase()
        const haystack = [
          itemDomain,
          String(item.applications || ''),
          String(item.problem_types || ''),
          String(item.category || ''),
          String(item.content || ''),
        ]
          .join(' ')
          .toLowerCase()
        const matchesDomain = normalizedFilter.some(
          (f) => itemDomain === f || itemDomain.includes(f) || (itemDomain === '' && haystack.includes(f))
        )
        if (!matchesDomain) continue
      }

      const docTf = this.tfMaps[i]
      let dot = 0
      for (const [tok, qw] of qWeights.entries()) {
        const count = docTf.get(tok)
        if (count) {
          const dw = (1 + Math.log(count)) * (this.idf.get(tok) ?? 1)
          dot += qw * dw
        }
      }
      const similarity = dot / (qNorm * this.norms[i])
      scored.push({ item, similarity })
    }

    scored.sort((a, b) => b.similarity - a.similarity)
    return deduplicateItems(
      scored.map(({ item, similarity }) => ({
        ...item,
        distance: Number(Math.max(0, 1 - similarity).toFixed(4)),
      })),
      nResults
    )
  }
}

function normalizeDedupKey(item: RetrievedItem): string {
  const title = String(item.metadata?.title || item.title || item.metadata?.name || item.name || '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ')
    .trim()
  return title || String(item.id || '')
}

function deduplicateItems(items: RetrievedItem[], limit: number): RetrievedItem[] {
  const seenTitles = new Set<string>()
  const seenUrls = new Set<string>()
  const unique: RetrievedItem[] = []

  for (const item of items) {
    const titleKey = normalizeDedupKey(item)
    const urlKey = String(item.url || item.metadata?.url || '').trim().toLowerCase()
    if (titleKey && seenTitles.has(titleKey)) continue
    if (urlKey && seenUrls.has(urlKey)) continue
    if (titleKey) seenTitles.add(titleKey)
    if (urlKey) seenUrls.add(urlKey)
    unique.push(item)
    if (unique.length >= limit) break
  }

  return unique
}

function isSurveyPaperMisclassifiedAsDataset(item: RetrievedItem): boolean {
  const id = String(item.id || '').toLowerCase()
  const title = String(item.title || item.name || item.metadata?.title || '').toLowerCase()
  return id.includes('openalex.org') && /\b(a survey|survey on|proceedings of|literature review)\b/i.test(title)
}

function countDuplicates(items: RetrievedItem[]): number {
  const seen = new Set<string>()
  let dupes = 0
  for (const item of items) {
    const key = normalizeDedupKey(item)
    if (!key) continue
    if (seen.has(key)) dupes++
    else seen.add(key)
  }
  return dupes
}

function loadJson(filename: string): RawRecord[] {
  const fullPath = path.join(DATA_DIR, filename)
  if (!fs.existsSync(fullPath)) return []
  return JSON.parse(fs.readFileSync(fullPath, 'utf-8')) as RawRecord[]
}

function loadApprovedFile(): ApprovedResourceRecord[] {
  try {
    if (!fs.existsSync(APPROVED_FILE)) return []
    const parsed = JSON.parse(fs.readFileSync(APPROVED_FILE, 'utf-8'))
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

function saveApprovedFile(records: ApprovedResourceRecord[]): void {
  const dir = path.dirname(APPROVED_FILE)
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true })
  }
  fs.writeFileSync(APPROVED_FILE, JSON.stringify(records, null, 2), 'utf-8')
}

function approvedToRawRecord(rec: ApprovedResourceRecord): RawRecord {
  const docLines = [
    `Title: ${rec.title}`,
    `Domain: ${rec.domain}`,
    rec.authors ? `Authors: ${rec.authors}` : '',
    rec.year ? `Year: ${rec.year}` : '',
    rec.doi ? `DOI: ${rec.doi}` : '',
    rec.url ? `Source URL: ${rec.url}` : '',
    rec.license ? `License: ${rec.license}` : '',
    rec.description ? `Description: ${rec.description}` : '',
    rec.filename ? `File: ${rec.filename}` : '',
  ].filter(Boolean)
  return {
    id: rec.id,
    type: rec.resource_type,
    title: rec.title,
    year: rec.year,
    domain: rec.domain,
    url: rec.url,
    authors: rec.authors,
    abstract: rec.description,
    original_metadata: {
      title: rec.title,
      name: rec.title,
      domain: rec.domain,
      year: rec.year,
      url: rec.url,
      source_url: rec.url,
      doi: rec.doi,
      authors: rec.authors,
      license: rec.license,
      description: rec.description,
      task: rec.format || '',
      source: 'user_approved',
    },
    original_document: docLines.join('\n'),
  }
}

let cachedStore: {
  papers: IndexedCollection
  datasets: IndexedCollection
  algorithms: IndexedCollection
  projects: IndexedCollection
  approved: ApprovedResourceRecord[]
  counts: { papers: number; datasets: number; algorithms: number; projects: number; approved_total: number }
  integrity: {
    duplicate_paper_titles: number
    duplicate_dataset_titles: number
    duplicate_algorithm_titles: number
    duplicate_project_titles: number
    misclassified_dataset_surveys: number
    algorithms_missing_domain: number
    datasets_missing_url: number
    papers_missing_url: number
  }
} | null = null

function getStore() {
  if (cachedStore) return cachedStore
  const approved = loadApprovedFile()
  const approvedPapers = approved.filter((r) => r.collection === 'papers').map((r) => normalizeRecord(approvedToRawRecord(r), 'paper'))
  const approvedDatasets = approved.filter((r) => r.collection === 'datasets').map((r) => normalizeRecord(approvedToRawRecord(r), 'dataset'))
  const approvedAlgorithms = approved.filter((r) => r.collection === 'algorithms').map((r) => normalizeRecord(approvedToRawRecord(r), 'algorithm'))
  const approvedProjects = approved.filter((r) => r.collection === 'projects').map((r) => normalizeRecord(approvedToRawRecord(r), 'project'))

  const papers = [...loadJson('papers.json').map((r) => normalizeRecord(r, 'paper')), ...approvedPapers]
  const datasets = [...loadJson('datasets.json').map((r) => normalizeRecord(r, 'dataset')), ...approvedDatasets]
  const algorithms = [...loadJson('algorithms.json').map((r) => normalizeRecord(r, 'algorithm')), ...approvedAlgorithms]
  const projects = [...loadJson('projects.json').map((r) => normalizeRecord(r, 'project')), ...approvedProjects]

  cachedStore = {
    papers: new IndexedCollection(papers),
    datasets: new IndexedCollection(datasets),
    algorithms: new IndexedCollection(algorithms),
    projects: new IndexedCollection(projects),
    approved,
    counts: {
      papers: papers.length,
      datasets: datasets.length,
      algorithms: algorithms.length,
      projects: projects.length,
      approved_total: approved.length,
    },
    integrity: {
      duplicate_paper_titles: countDuplicates(papers),
      duplicate_dataset_titles: countDuplicates(datasets),
      duplicate_algorithm_titles: countDuplicates(algorithms),
      duplicate_project_titles: countDuplicates(projects),
      misclassified_dataset_surveys: datasets.filter(isSurveyPaperMisclassifiedAsDataset).length,
      algorithms_missing_domain: algorithms.filter((a) => !String(a.domain || a.metadata?.domain || '').trim()).length,
      datasets_missing_url: datasets.filter((d) => !String(d.url || d.metadata?.url || '').trim()).length,
      papers_missing_url: papers.filter((p) => !String(p.url || p.metadata?.url || '').trim()).length,
    },
  }
  return cachedStore
}

export function getKnowledgeCounts() {
  return getStore().counts
}

export function getKnowledgeIntegrityReport() {
  const store = getStore()
  return {
    counts: store.counts,
    ...store.integrity,
  }
}

export function getApprovedResources(): ApprovedResourceRecord[] {
  return getStore().approved
}

export function checkDuplicateResource(candidate: {
  title: string
  url?: string
  doi?: string
  resource_type: ApprovedResourceRecord['resource_type']
}): { isDuplicate: boolean; matchReason?: string; existingId?: string; existingTitle?: string } {
  const store = getStore()
  const normTitle = candidate.title.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()
  const normUrl = (candidate.url || '').trim().toLowerCase()
  const normDoi = (candidate.doi || '').trim().toLowerCase().replace(/^https?:\/\/doi\.org\//, '')

  const collections =
    candidate.resource_type === 'paper'
      ? store.papers.items
      : candidate.resource_type === 'dataset'
        ? store.datasets.items
        : candidate.resource_type === 'algorithm'
          ? store.algorithms.items
          : [...store.papers.items, ...store.datasets.items, ...store.algorithms.items, ...store.projects.items]

  for (const item of collections) {
    const itemTitle = String(item.title || item.name || item.metadata?.title || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()
    const itemUrl = String(item.url || item.metadata?.url || '').trim().toLowerCase()
    const itemDoi = String(item.metadata?.doi || '').trim().toLowerCase().replace(/^https?:\/\/doi\.org\//, '')
    if (normDoi && itemDoi && normDoi === itemDoi) {
      return { isDuplicate: true, matchReason: 'Matching DOI already exists', existingId: item.id, existingTitle: item.title || item.name }
    }
    if (normUrl && itemUrl && normUrl === itemUrl) {
      return { isDuplicate: true, matchReason: 'Matching URL already exists', existingId: item.id, existingTitle: item.title || item.name }
    }
    if (normTitle && itemTitle && normTitle === itemTitle) {
      return { isDuplicate: true, matchReason: 'Matching title already exists', existingId: item.id, existingTitle: item.title || item.name }
    }
  }

  // Also check approved technologies / repos / docs stored in approved_resources.json
  for (const rec of store.approved) {
    const recTitle = rec.title.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()
    const recUrl = (rec.url || '').trim().toLowerCase()
    if (normUrl && recUrl && normUrl === recUrl) {
      return { isDuplicate: true, matchReason: 'Matching URL already approved', existingId: rec.id, existingTitle: rec.title }
    }
    if (normTitle && recTitle && normTitle === recTitle) {
      return { isDuplicate: true, matchReason: 'Matching title already approved', existingId: rec.id, existingTitle: rec.title }
    }
  }

  return { isDuplicate: false }
}

export function addApprovedResource(record: Omit<ApprovedResourceRecord, 'id' | 'approved_at' | 'source'>): {
  record: ApprovedResourceRecord
  retrievalVerified: boolean
} {
  const dup = checkDuplicateResource({
    title: record.title,
    url: record.url,
    doi: record.doi,
    resource_type: record.resource_type,
  })
  if (dup.isDuplicate) {
    const err = new Error(`Duplicate resource detected: ${dup.matchReason} (${dup.existingTitle || dup.existingId}).`)
    ;(err as any).statusCode = 409
    throw err
  }

  const existing = loadApprovedFile()
  const slug = record.title.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 24) || 'item'
  const id = `approved_${record.resource_type}_${Date.now().toString(36)}_${slug}`
  const saved: ApprovedResourceRecord = {
    ...record,
    id,
    approved_at: new Date().toISOString(),
    source: 'user_approved',
  }

  saveApprovedFile([saved, ...existing])
  cachedStore = null // Reload live index cleanly so retrieval reflects the approved addition

  let retrievalVerified = true
  if (saved.collection === 'papers' || saved.collection === 'datasets' || saved.collection === 'algorithms' || saved.collection === 'projects') {
    const colType =
      saved.collection === 'papers'
        ? 'paper'
        : saved.collection === 'datasets'
          ? 'dataset'
          : saved.collection === 'algorithms'
            ? 'algorithm'
            : 'project'
    const hits = searchCollection(colType, saved.title, 5, null)
    retrievalVerified = hits.some((h) => h.id === saved.id)
  }

  return { record: saved, retrievalVerified }
}

function calculateAlgorithmScore(result: RetrievedItem, query: string, domain: string): number {
  const meta = result.metadata || {}
  const semanticScore = 1.0 / (1.0 + Math.max(0, result.distance))
  const queryText = query.toLowerCase()
  const algoName = String(meta.name || '').toLowerCase()
  const problemTypes = String(meta.problem_types || '').toLowerCase()
  const applications = String(meta.recommended_applications || '').toLowerCase()
  const contentText = (result.content || '').toLowerCase()

  const domainKeywordMap: Record<string, string[]> = {
    'Computer Vision': ['computer vision', 'image', 'image classification', 'image recognition', 'object detection', 'traffic sign', 'medical image', 'plant disease'],
    'Healthcare AI': ['healthcare', 'medical', 'medical image', 'disease', 'diagnosis', 'patient', 'clinical', 'clinical data', 'health prediction', 'risk prediction'],
    'Healthcare / Medical AI': ['healthcare', 'medical', 'medical image', 'disease', 'diagnosis', 'patient', 'clinical', 'clinical data', 'health prediction', 'risk prediction'],
    Cybersecurity: ['cybersecurity', 'network', 'intrusion', 'anomaly', 'fraud', 'security'],
    Education: ['education', 'student', 'academic', 'learning', 'performance'],
    'Generative AI': ['generative ai', 'llm', 'language model', 'rag', 'retrieval', 'document analysis', 'question answering'],
    'LLM / RAG': ['generative ai', 'llm', 'language model', 'rag', 'retrieval', 'document analysis', 'question answering'],
    'Natural Language Processing': ['nlp', 'natural language', 'text', 'sentiment', 'translation', 'summarization', 'classification'],
    Agriculture: ['agriculture', 'plant', 'crop', 'disease detection', 'leaf', 'farming'],
  }

  let domainScore = 0
  for (const kw of domainKeywordMap[domain] ?? []) {
    if (applications.includes(kw)) domainScore += 1.0
    else if (contentText.includes(kw)) domainScore += 0.5
  }
  domainScore = Math.min(1.0, domainScore)

  const taskKeywords = [
    'classification', 'recognition', 'detection', 'prediction', 'regression',
    'clustering', 'anomaly', 'intrusion', 'text', 'image', 'question answering',
    'recommendation', 'semantic search', 'document analysis', 'risk prediction',
    'medical diagnosis', 'disease prediction', 'clinical prediction',
  ]
  let taskScore = 0
  for (const kw of taskKeywords) {
    if (queryText.includes(kw)) {
      if (problemTypes.includes(kw)) taskScore += 0.2
      else if (contentText.includes(kw)) taskScore += 0.1
    }
  }
  taskScore = Math.min(1.0, taskScore)

  const qWords = new Set(queryText.replace(/[,.]/g, ' ').split(/\s+/))
  const appWords = new Set(applications.replace(/,/g, ' ').split(/\s+/))
  let overlap = 0
  for (const w of qWords) {
    if (w.length >= 4 && appWords.has(w)) overlap++
  }
  const applicationScore = Math.min(1.0, overlap * 0.15)

  const isHealth = domain === 'Healthcare AI' || domain === 'Healthcare / Medical AI'
  const tabularHealth = [
    'patient data', 'clinical data', 'medical data', 'health data', 'patient records',
    'clinical records', 'heart disease', 'disease prediction', 'disease risk', 'risk prediction',
    'cholesterol', 'blood pressure', 'blood sugar',
  ].some((k) => queryText.includes(k))
  const imageHealth = [
    'medical image', 'x-ray', 'xray', 'mri', 'ct scan', 'ultrasound', 'retinal image',
    'microscopy', 'radiology', 'tumor image', 'skin lesion', 'histopathology',
  ].some((k) => queryText.includes(k))

  let bonus = 0
  if (domain === 'Computer Vision') {
    if (['convolutional neural network (cnn)', 'resnet', 'transfer learning'].includes(algoName)) bonus += 0.35
  } else if (isHealth) {
    if (tabularHealth) {
      if (algoName === 'random forest' || algoName === 'xgboost') bonus += 0.4
      else if (algoName === 'logistic regression') bonus += 0.35
      else if (['convolutional neural network (cnn)', 'resnet', 'transfer learning'].includes(algoName)) bonus -= 0.2
    } else if (imageHealth) {
      if (algoName === 'convolutional neural network (cnn)' || algoName === 'resnet') bonus += 0.4
      else if (algoName === 'transfer learning') bonus += 0.35
      else if (['random forest', 'xgboost', 'logistic regression'].includes(algoName)) bonus -= 0.1
    } else {
      if (['random forest', 'xgboost', 'logistic regression'].includes(algoName)) bonus += 0.2
      else if (['convolutional neural network (cnn)', 'resnet', 'transfer learning'].includes(algoName)) bonus += 0.1
    }
  } else if (domain === 'Cybersecurity') {
    if (['isolation forest', 'random forest', 'xgboost'].includes(algoName)) bonus += 0.35
  } else if (domain === 'Education') {
    if (['random forest', 'xgboost', 'logistic regression', 'k-means clustering'].includes(algoName)) bonus += 0.35
  } else if (domain === 'Generative AI' || domain === 'LLM / RAG' || domain === 'Natural Language Processing') {
    if (['rag', 'semantic search', 'embeddings', 'transformer', 'bert'].includes(algoName)) bonus += 0.35
  } else if (domain === 'Agriculture') {
    if (['convolutional neural network (cnn)', 'resnet', 'transfer learning'].includes(algoName)) bonus += 0.3
  }

  const final = semanticScore * 0.3 + domainScore * 0.25 + taskScore * 0.2 + applicationScore * 0.1 + bonus
  return Number(Math.max(0, Math.min(1, final)).toFixed(4))
}

function calculateDatasetScore(result: RetrievedItem, query: string, domain: string): number {
  const meta = result.metadata || {}
  const semanticScore = 1.0 / (1.0 + Math.max(0, result.distance))
  const queryText = query.toLowerCase()
  const dsName = String(meta.name || '').toLowerCase()
  const dsDesc = String(meta.description || '').toLowerCase()
  const dsTask = String(meta.task || '').toLowerCase()
  const dsDomain = String(meta.domain || '').toLowerCase()
  const dsSource = String(meta.source || '').toLowerCase()
  const contentText = (result.content || '').toLowerCase()
  const combined = `${dsName} ${dsDesc} ${dsTask} ${dsDomain} ${dsSource} ${contentText}`

  const domainKeywordMap: Record<string, string[]> = {
    'Computer Vision': ['computer vision', 'image', 'images', 'image classification', 'object detection', 'traffic sign', 'visual recognition'],
    Agriculture: ['agriculture', 'crop', 'plant', 'leaf', 'plant disease', 'crop disease', 'farming', 'agricultural'],
    'Healthcare AI': ['healthcare', 'medical', 'patient', 'clinical', 'disease', 'heart disease', 'medical imaging', 'health'],
    'Healthcare / Medical AI': ['healthcare', 'medical', 'patient', 'clinical', 'disease', 'heart disease', 'medical imaging', 'health'],
    Cybersecurity: ['cybersecurity', 'network', 'intrusion', 'malware', 'attack', 'security', 'anomaly', 'cyber'],
    Education: ['education', 'student', 'academic', 'learning', 'school', 'student performance', 'educational'],
    'Generative AI': ['generative ai', 'llm', 'large language model', 'language model', 'nlp', 'natural language', 'text', 'document', 'question answering', 'retrieval', 'rag', 'research paper'],
    'LLM / RAG': ['generative ai', 'llm', 'large language model', 'language model', 'nlp', 'natural language', 'text', 'document', 'question answering', 'retrieval', 'rag', 'research paper'],
    'Natural Language Processing': ['generative ai', 'llm', 'large language model', 'language model', 'nlp', 'natural language', 'text', 'document', 'question answering', 'retrieval', 'rag', 'research paper'],
  }

  let domainScore = 0
  for (const kw of domainKeywordMap[domain] ?? []) {
    if (dsDomain.includes(kw)) domainScore += 0.3
    else if (dsTask.includes(kw)) domainScore += 0.2
    else if (dsDesc.includes(kw)) domainScore += 0.1
    else if (dsName.includes(kw)) domainScore += 0.1
    else if (contentText.includes(kw)) domainScore += 0.05
  }
  domainScore = Math.min(1.0, domainScore)

  const taskKeywords = [
    'classification', 'detection', 'prediction', 'regression', 'clustering',
    'question answering', 'question-answering', 'qa', 'retrieval', 'semantic search',
    'document understanding', 'document analysis', 'text generation', 'summarization',
    'language modeling', 'nlp', 'embedding',
  ]
  let taskScore = 0
  for (const kw of taskKeywords) {
    if (queryText.includes(kw)) {
      if (dsTask.includes(kw)) taskScore += 0.2
      else if (dsDesc.includes(kw)) taskScore += 0.1
      else if (combined.includes(kw)) taskScore += 0.05
    }
  }
  taskScore = Math.min(1.0, taskScore)

  const qWords = new Set(queryText.replace(/[,.:]/g, ' ').split(/\s+/))
  const dWords = new Set(combined.replace(/[,.:/]/g, ' ').split(/\s+/))
  let overlap = 0
  for (const w of qWords) {
    if (w.length >= 4 && dWords.has(w)) overlap++
  }
  const directMatch = Math.min(1.0, overlap * 0.1)

  let bonus = 0
  if (domain === 'Generative AI' || domain === 'LLM / RAG' || domain === 'Natural Language Processing') {
    const kws = ['arxiv', 'research paper', 'document', 'question answering', 'squad', 'retrieval', 'rag', 'llm', 'text', 'nlp', 'embedding', 'semantic search']
    const hits = kws.filter((k) => combined.includes(k)).length
    if (hits >= 3) bonus += 0.3
    else if (hits >= 2) bonus += 0.2
    else if (hits >= 1) bonus += 0.1
    if (dsName.includes('arxiv')) bonus += 0.3
    if (dsName.includes('squad') || combined.includes('question answering')) bonus += 0.2
  } else if (domain === 'Computer Vision' && ['image', 'images', 'object detection', 'image classification'].some((k) => combined.includes(k))) {
    bonus += 0.2
  } else if (domain === 'Agriculture' && ['crop', 'plant', 'plant disease', 'crop disease', 'agriculture'].some((k) => combined.includes(k))) {
    bonus += 0.2
  } else if ((domain === 'Healthcare AI' || domain === 'Healthcare / Medical AI') && ['patient', 'clinical', 'medical', 'healthcare', 'disease'].some((k) => combined.includes(k))) {
    bonus += 0.2
  } else if (domain === 'Cybersecurity' && ['intrusion', 'network', 'cybersecurity', 'malware', 'security'].some((k) => combined.includes(k))) {
    bonus += 0.2
  } else if (domain === 'Education' && ['student', 'education', 'academic', 'learning'].some((k) => combined.includes(k))) {
    bonus += 0.2
  }

  // Demote OpenAlex survey papers that were indexed inside datasets.json without altering source data
  const surveyPenalty = isSurveyPaperMisclassifiedAsDataset(result) ? -0.35 : 0

  const final = semanticScore * 0.3 + domainScore * 0.3 + taskScore * 0.15 + directMatch * 0.1 + bonus + surveyPenalty
  return Number(Math.max(0, Math.min(1, final)).toFixed(4))
}

export function retrieveKnowledge(query: string, domain: string) {
  const store = getStore()
  const domainFilter = getDomainFilter(domain)

  let similarProjects = store.projects.search(query, 5, domainFilter)
  if (similarProjects.length === 0) {
    similarProjects = store.projects.search(query, 5, null)
  }

  let algorithmRetrievalMode = 'domain_filtered'
  let algoCandidates = store.algorithms.search(query, 12, domainFilter)
  // Always merge top unfiltered core algorithms lacking explicit domain metadata so
  // curated entries (e.g. algorithm_001..015: CNN, ResNet, XGBoost, Random Forest) can rank.
  const coreUnlabeledAlgos = store.algorithms
    .search(query, 15, null)
    .filter((a) => !String(a.domain || a.metadata?.domain || '').trim())
  if (algoCandidates.length === 0) {
    algoCandidates = store.algorithms.search(query, 12, null)
    algorithmRetrievalMode = 'fallback_unfiltered'
  } else if (coreUnlabeledAlgos.length > 0) {
    algoCandidates = deduplicateItems([...algoCandidates, ...coreUnlabeledAlgos], 20)
  }
  const recommendedAlgorithms = deduplicateItems(
    algoCandidates
      .map((item) => ({ ...item, relevance_score: calculateAlgorithmScore(item, query, domain) }))
      .sort((a, b) => (b.relevance_score ?? 0) - (a.relevance_score ?? 0)),
    5
  )

  const domainDatasets = store.datasets.search(query, 12, domainFilter)
  const datasetCandidates =
    domainDatasets.length >= 5
      ? domainDatasets
      : deduplicateItems([...domainDatasets, ...store.datasets.search(query, 15, null)], 20)
  const nonSurveyCandidates = datasetCandidates.filter((d) => !isSurveyPaperMisclassifiedAsDataset(d))
  const finalDatasetPool = nonSurveyCandidates.length >= 3 ? nonSurveyCandidates : datasetCandidates
  const relevantDatasets = deduplicateItems(
    finalDatasetPool
      .map((item) => ({ ...item, relevance_score: calculateDatasetScore(item, query, domain) }))
      .sort((a, b) => (b.relevance_score ?? 0) - (a.relevance_score ?? 0)),
    5
  )

  let paperRetrievalMode = 'domain_filtered'
  let relevantPapers = store.papers.search(query, 5, domainFilter)
  if (relevantPapers.length === 0) {
    relevantPapers = store.papers.search(query, 5, null)
    paperRetrievalMode = 'fallback_unfiltered'
  }

  return {
    similar_projects: similarProjects,
    recommended_algorithms: recommendedAlgorithms,
    relevant_datasets: relevantDatasets,
    relevant_papers: relevantPapers,
    paper_retrieval_mode: paperRetrievalMode,
    algorithm_retrieval_mode: algorithmRetrievalMode,
  }
}

export function searchCollection(type: 'paper' | 'dataset' | 'algorithm' | 'project', query: string, nResults = 5, domain?: string | null) {
  const store = getStore()
  const filter = domain ? getDomainFilter(domain) : null
  if (type === 'paper') return store.papers.search(query, nResults, filter)
  if (type === 'dataset') return store.datasets.search(query, nResults, filter)
  if (type === 'algorithm') return store.algorithms.search(query, nResults, filter)
  return store.projects.search(query, nResults, filter)
}
