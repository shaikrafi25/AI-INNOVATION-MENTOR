export interface ComplexityFactor {
  factor: string
  score: number
  weight: number
  reason: string
}

export interface ComplexityResult {
  score: number
  level: string
  factors: ComplexityFactor[]
  estimated_effort: {
    min_hours: number
    max_hours: number
    unit: string
    estimated_weeks: string
    basis: string
  }
  key_challenges: string[]
  assumptions: string[]
  limitations: string[]
  assumptions_and_limitations: {
    known: string[]
    estimated: string[]
    unknown: string[]
  }
  reasoning: string
  evidence: {
    domain: string
    algorithms: string[]
    datasets: string[]
    papers: string[]
    similar_projects: string[]
    technology_sources: string[]
    algorithm_retrieval_mode: string
  }
}

const WEIGHT_ALGORITHM = 0.25
const WEIGHT_DATA = 0.20
const WEIGHT_TECHNOLOGY = 0.20
const WEIGHT_SCOPE = 0.15
const WEIGHT_RESEARCH = 0.10
const WEIGHT_DEPLOYMENT = 0.10

const DOMAIN_BASELINES: Record<string, number> = {
  'Healthcare / Medical AI': 65.0,
  'Healthcare AI': 65.0,
  'Computer Vision': 60.0,
  'Natural Language Processing': 55.0,
  NLP: 55.0,
  'LLM / RAG': 65.0,
  'Generative AI': 65.0,
  'Speech / Audio': 60.0,
  'Audio & Speech Processing': 60.0,
  'Time Series': 50.0,
  'Time Series & Forecasting': 50.0,
  Cybersecurity: 60.0,
  Robotics: 70.0,
  'Reinforcement Learning': 75.0,
  'General AI': 50.0,
}

function round1(val: number): number {
  return Math.round(val * 10) / 10
}

function toTitle(str: string): string {
  return str.replace(/\b\w/g, (c) => c.toUpperCase())
}

function evaluateAlgorithmFactor(algorithms: any[]): ComplexityFactor {
  if (!algorithms.length) {
    return {
      factor: 'Algorithm Complexity',
      score: 45.0,
      weight: WEIGHT_ALGORITHM,
      reason: 'No explicit algorithms retrieved; baseline heuristic for general machine learning applied.',
    }
  }

  const scores: number[] = []
  const reasons: string[] = []

  for (const algo of algorithms) {
    const meta = algo?.metadata ?? {}
    const name = String(meta.name || algo?.name || '').toLowerCase()
    const category = String(meta.category || algo?.category || '').toLowerCase()
    const rawComplexity = String(meta.complexity || algo?.complexity || '').trim().toLowerCase()

    let algoScore: number | null = null
    if (rawComplexity.includes('high')) {
      algoScore = 80.0
      reasons.push(`${toTitle(name) || 'Algorithm'} has documented High complexity in knowledge base.`)
    } else if (rawComplexity.includes('medium') || rawComplexity.includes('moderate')) {
      algoScore = 55.0
      reasons.push(`${toTitle(name) || 'Algorithm'} has documented Medium complexity in knowledge base.`)
    } else if (rawComplexity.includes('low')) {
      algoScore = 30.0
      reasons.push(`${toTitle(name) || 'Algorithm'} has documented Low complexity in knowledge base.`)
    }

    if (algoScore === null) {
      if (['transformer', 'bert', 'gpt', 'roberta', 'diffusion', 'gan', 'llm', 'rag', 'gnn'].some((k) => name.includes(k) || category.includes(k))) {
        algoScore = 80.0
        reasons.push(`${toTitle(name) || 'Algorithm'} involves deep transformer/generative architecture.`)
      } else if (['cnn', 'resnet', 'vgg', 'yolo', 'mobilenet', 'lstm', 'gru', 'deep learning', 'neural'].some((k) => name.includes(k) || category.includes(k))) {
        algoScore = 68.0
        reasons.push(`${toTitle(name) || 'Algorithm'} involves deep neural network training.`)
      } else if (['xgboost', 'lightgbm', 'catboost', 'random forest', 'gradient boost', 'ensemble'].some((k) => name.includes(k) || category.includes(k))) {
        algoScore = 50.0
        reasons.push(`${toTitle(name) || 'Algorithm'} uses tree-based ensemble methods.`)
      } else if (['logistic regression', 'linear regression', 'naive bayes', 'svm', 'knn', 'k-means'].some((k) => name.includes(k) || category.includes(k))) {
        algoScore = 32.0
        reasons.push(`${toTitle(name) || 'Algorithm'} uses classical statistical/ML modeling.`)
      } else {
        algoScore = 50.0
        reasons.push(`${toTitle(name) || 'Algorithm'} standard machine learning model.`)
      }
    }

    scores.push(algoScore)
  }

  scores.sort((a, b) => b - a)
  const overhead = Math.min(15.0, 4.0 * (scores.length - 1))
  const finalScore = Math.min(95.0, scores[0] + overhead)

  let summary = reasons.slice(0, 2).join('; ')
  if (scores.length > 1) {
    summary += ` Multi-algorithm pipeline adds +${overhead.toFixed(0)} integration overhead.`
  }

  return {
    factor: 'Algorithm Complexity',
    score: round1(finalScore),
    weight: WEIGHT_ALGORITHM,
    reason: summary,
  }
}

function evaluateDataFactor(datasets: any[], domain: string, description: string): ComplexityFactor {
  const descLower = description.toLowerCase()
  const domainLower = domain.toLowerCase()

  if (!datasets.length) {
    return {
      factor: 'Data Complexity',
      score: 75.0,
      weight: WEIGHT_DATA,
      reason: 'No pre-matched datasets retrieved from knowledge base; project will require custom data collection, cleaning, and preparation.',
    }
  }

  const isVision =
    domainLower.includes('vision') ||
    ['image', 'leaf', 'plant', 'camera', 'photo', 'video', 'visual'].some((k) => descLower.includes(k))
  const isMedicalImaging =
    (domainLower.includes('health') || domainLower.includes('medical')) &&
    ['mri', 'ct', 'x-ray', 'dicom', 'scan', 'ultrasound'].some((k) => descLower.includes(k))
  const isAudio =
    domainLower.includes('audio') ||
    domainLower.includes('speech') ||
    ['voice', 'audio', 'sound'].some((k) => descLower.includes(k))
  const isNlp =
    domainLower.includes('nlp') ||
    domainLower.includes('language') ||
    ['text', 'document', 'chat', 'sentiment'].some((k) => descLower.includes(k))
  const isTabular = ['tabular', 'csv', 'clinical record', 'patient records', 'database', 'transactions'].some((k) =>
    descLower.includes(k)
  )

  let dataScore = 50.0
  const reasonParts: string[] = [`${datasets.length} verified dataset(s) retrieved`]

  if (isMedicalImaging) {
    dataScore = 85.0
    reasonParts.push('clinical imaging data requires strict validation, normalization, and regulatory considerations')
  } else if (isVision) {
    dataScore = 65.0
    reasonParts.push('image data requires spatial resizing, augmentation, and color normalization')
  } else if (isAudio) {
    dataScore = 70.0
    reasonParts.push('audio data requires spectrogram conversion, noise filtering, and temporal segmentation')
  } else if (isNlp) {
    dataScore = 55.0
    reasonParts.push('unstructured text requires tokenization, vocabulary mapping, and sequence padding')
  } else if (isTabular) {
    dataScore = 40.0
    reasonParts.push('structured tabular data requires standard scaling, missing value imputation, and encoding')
  } else {
    dataScore = 50.0
    reasonParts.push('standard preprocessing and feature extraction required')
  }

  if (datasets.length > 3) {
    dataScore = Math.min(90.0, dataScore + 5.0)
    reasonParts.push('multi-dataset fusion required')
  }

  return {
    factor: 'Data Complexity',
    score: round1(dataScore),
    weight: WEIGHT_DATA,
    reason: `${reasonParts.join('; ')}.`,
  }
}

function evaluateTechnologyFactor(technologies: any[]): ComplexityFactor {
  if (!technologies.length) {
    return {
      factor: 'Technology / Integration Complexity',
      score: 45.0,
      weight: WEIGHT_TECHNOLOGY,
      reason: 'Minimal baseline technology stack assumed (Python + core scientific packages).',
    }
  }

  const techCount = technologies.length
  const categories = new Set<string>()
  const names: string[] = []
  for (const t of technologies) {
    if (t && typeof t === 'object') {
      if (t.category) categories.add(String(t.category))
      if (t.name) names.push(String(t.name))
    }
  }

  const baseScore = 35.0 + Math.min(35.0, techCount * 5.0)
  const layerOverhead = Math.min(15.0, categories.size * 3.0)
  const totalScore = Math.min(95.0, baseScore + layerOverhead)

  return {
    factor: 'Technology / Integration Complexity',
    score: round1(totalScore),
    weight: WEIGHT_TECHNOLOGY,
    reason: `Multi-component architecture with ${techCount} technologies across ${categories.size} functional layers (${names.slice(0, 3).join(', ')}, etc.), requiring robust interface contracts and dependency management.`,
  }
}

function evaluateScopeFactor(description: string, domain: string): ComplexityFactor {
  const baseScope = DOMAIN_BASELINES[domain] ?? 50.0
  const words = description.trim().split(/\s+/).filter(Boolean).length

  let score = baseScope
  let reason = `Standard domain scope for ${domain} projects.`
  if (words > 60) {
    score = Math.min(90.0, baseScope + 10.0)
    reason = `Comprehensive project scope in ${domain} with multiple operational objectives and sub-tasks.`
  } else if (words < 20) {
    score = Math.max(25.0, baseScope - 10.0)
    reason = `Focused, single-objective project scope in ${domain}.`
  }

  return {
    factor: 'Scope & Architecture Complexity',
    score: round1(score),
    weight: WEIGHT_SCOPE,
    reason,
  }
}

function evaluateResearchFactor(papers: any[], similarProjects: any[]): ComplexityFactor {
  let score = 50.0
  const reasons: string[] = []

  let advancedCount = 0
  let beginnerCount = 0
  for (const p of similarProjects) {
    const diff = String(p?.metadata?.difficulty || '').toLowerCase()
    if (diff.includes('advanced')) advancedCount++
    else if (diff.includes('beginner')) beginnerCount++
  }

  if (advancedCount > 0) {
    score += 15.0
    reasons.push('Similar benchmark projects in knowledge base are categorized as Advanced difficulty')
  } else if (beginnerCount > 0) {
    score -= 15.0
    reasons.push('Similar benchmark projects are categorized as Beginner/Introductory')
  }

  if (papers.length >= 3) {
    reasons.push(`${papers.length} research papers provide verified academic baselines for comparative evaluation`)
  } else if (papers.length === 0) {
    score += 10.0
    reasons.push('Sparse academic literature retrieved; requires independent experimental validation')
  } else {
    reasons.push('Moderate academic reference material available for algorithm benchmarking')
  }

  return {
    factor: 'Research & Experimentation Complexity',
    score: round1(Math.max(20.0, Math.min(90.0, score))),
    weight: WEIGHT_RESEARCH,
    reason: `${reasons.join('; ')}.`,
  }
}

function evaluateDeploymentFactor(description: string, technologies: any[]): ComplexityFactor {
  const descLower = description.toLowerCase()
  const techNames = technologies.map((t) => String(t?.name || '').toLowerCase())

  if (['mobile', 'edge', 'raspberry', 'embedded', 'iot', 'android', 'ios'].some((k) => descLower.includes(k))) {
    return {
      factor: 'Deployment Complexity',
      score: 80.0,
      weight: WEIGHT_DEPLOYMENT,
      reason: 'Edge/mobile deployment requires model quantization, memory pruning, and hardware acceleration.',
    }
  }
  if (['real-time', 'realtime', 'low latency', 'stream', 'live'].some((k) => descLower.includes(k))) {
    return {
      factor: 'Deployment Complexity',
      score: 70.0,
      weight: WEIGHT_DEPLOYMENT,
      reason: 'Real-time inference demands strict latency optimization and concurrent request handling.',
    }
  }
  if (['fastapi', 'flask', 'django', 'docker', 'react'].some((k) => techNames.includes(k))) {
    return {
      factor: 'Deployment Complexity',
      score: 55.0,
      weight: WEIGHT_DEPLOYMENT,
      reason: 'Standard REST API and client integration with model containerization.',
    }
  }
  return {
    factor: 'Deployment Complexity',
    score: 40.0,
    weight: WEIGHT_DEPLOYMENT,
    reason: 'Offline batch processing or local standalone execution environment.',
  }
}

export function classifyComplexity(score: number): string {
  if (score <= 30.0) return 'Low'
  if (score <= 60.0) return 'Moderate'
  if (score <= 80.0) return 'High'
  return 'Very High'
}

export function estimateComplexity(params: {
  title: string
  description: string
  domain: string
  algorithms?: any[]
  datasets?: any[]
  papers?: any[]
  similarProjects?: any[]
  technologies?: any[]
  algorithmRetrievalMode?: string
}): ComplexityResult {
  const algorithms = params.algorithms ?? []
  const datasets = params.datasets ?? []
  const papers = params.papers ?? []
  const similarProjects = params.similarProjects ?? []
  const technologies = params.technologies ?? []

  const factorAlgo = evaluateAlgorithmFactor(algorithms)
  const factorData = evaluateDataFactor(datasets, params.domain, params.description)
  const factorTech = evaluateTechnologyFactor(technologies)
  const factorScope = evaluateScopeFactor(params.description, params.domain)
  const factorResearch = evaluateResearchFactor(papers, similarProjects)
  const factorDeploy = evaluateDeploymentFactor(params.description, technologies)

  const factors = [factorAlgo, factorData, factorTech, factorScope, factorResearch, factorDeploy]
  const rawTotal = factors.reduce((sum, f) => sum + f.score * f.weight, 0)
  const score = round1(Math.max(0, Math.min(100, rawTotal)))
  const level = classifyComplexity(score)

  let minHours = 60
  let maxHours = 120
  let estimatedWeeks = '4-6 weeks (part-time, ~15-20 hrs/week)'
  if (score <= 30.0) {
    minHours = 30
    maxHours = 60
    estimatedWeeks = '2-3 weeks (part-time, ~15-20 hrs/week)'
  } else if (score <= 60.0) {
    minHours = 60
    maxHours = 120
    estimatedWeeks = '4-6 weeks (part-time, ~15-20 hrs/week)'
  } else if (score <= 80.0) {
    minHours = 120
    maxHours = 220
    estimatedWeeks = '7-11 weeks (part-time, ~15-20 hrs/week)'
  } else {
    minHours = 220
    maxHours = 360
    estimatedWeeks = '12-18 weeks (part-time, ~15-20 hrs/week)'
  }

  const domainLower = params.domain.toLowerCase()
  const descLower = params.description.toLowerCase()
  const challenges: string[] = []

  if (domainLower.includes('vision') || (domainLower.includes('agri') && ['image', 'leaf', 'plant', 'photo'].some((k) => descLower.includes(k)))) {
    challenges.push('Addressing visual variability (lighting conditions, background clutter, and camera angles).')
    challenges.push('Dataset augmentation and class balance to prevent deep model overfitting.')
  } else if (domainLower.includes('health') || domainLower.includes('medical')) {
    challenges.push('High stakes of clinical false negatives and regulatory compliance for patient safety.')
    challenges.push('Managing class imbalance in diagnostic anomaly detection.')
  } else if (['nlp', 'language', 'llm', 'rag', 'generative'].some((k) => domainLower.includes(k))) {
    challenges.push('Mitigating factual hallucinations and maintaining prompt context coherence.')
    challenges.push('Balancing LLM inference latency with token retrieval precision.')
  } else if (domainLower.includes('time series')) {
    challenges.push('Handling non-stationary trends, seasonality, and missing observation intervals.')
  }

  const algoNames = algorithms.map((a) => String(a?.name || a?.metadata?.name || '').toLowerCase())
  if (algoNames.some((a) => a.includes('cnn') || a.includes('resnet') || a.includes('yolo'))) {
    challenges.push('Tuning convolutional hyperparameters, transfer learning backbones, and GPU memory usage.')
  }
  if (algoNames.some((a) => a.includes('xgboost') || a.includes('random forest'))) {
    challenges.push('Rigorous feature engineering and hyperparameter optimization to prevent tabular overfitting.')
  }
  challenges.push('Integrating asynchronous API endpoints with intensive machine learning inference pipelines.')

  const known = [
    `Target domain resolved as '${params.domain}'.`,
    `${algorithms.length} algorithm(s) identified from retrieval and reasoning.`,
    `${datasets.length} candidate dataset(s) matched in knowledge base.`,
  ]
  const estimated = [
    'Data preprocessing and normalization workload estimated based on domain standards.',
    'Development effort range estimated based on standard student/engineer part-time velocity (~15-20 hrs/week).',
    'Integration complexity estimated from the multi-tier component dependencies.',
  ]
  const unknown = [
    'Exact compute infrastructure (GPU vs. CPU runtime availability) is unspecified.',
    'Production concurrency, throughput requirements, and SLA thresholds are unspecified.',
    'Availability of pre-labeled custom domain datasets vs. raw unlabeled data is unverified.',
  ]

  const techSources = Array.from(
    new Set(technologies.map((t) => String(t?.source || 'implementation_reasoning')).filter(Boolean))
  )

  return {
    score,
    level,
    factors,
    estimated_effort: {
      min_hours: minHours,
      max_hours: maxHours,
      unit: 'hours',
      estimated_weeks: estimatedWeeks,
      basis: `Derived from normalized multi-factor complexity score of ${score}/100.`,
    },
    key_challenges: challenges.slice(0, 4),
    assumptions: [...known, ...estimated],
    limitations: unknown,
    assumptions_and_limitations: { known, estimated, unknown },
    reasoning: `Project '${params.title}' in domain '${params.domain}' is evaluated as ${level} complexity with an overall score of ${score}/100. The primary cost drivers are ${factorAlgo.factor} (${factorAlgo.score}/100), ${factorData.factor} (${factorData.score}/100), and ${factorTech.factor} (${factorTech.score}/100). Estimated implementation effort is ${minHours}-${maxHours} hours.`,
    evidence: {
      domain: params.domain,
      algorithms: algorithms.map((a) => String(a?.id || a?.metadata?.algorithm_id || a?.name)).filter(Boolean),
      datasets: datasets.map((d) => String(d?.id || d?.metadata?.dataset_id || d?.name)).filter(Boolean),
      papers: papers.map((p) => String(p?.id || p?.metadata?.paper_id || p?.title)).filter(Boolean),
      similar_projects: similarProjects.map((sp) => String(sp?.id || sp?.metadata?.project_id || sp?.title)).filter(Boolean),
      technology_sources: techSources.length ? techSources : ['implementation_reasoning'],
      algorithm_retrieval_mode: params.algorithmRetrievalMode || 'domain_filtered',
    },
  }
}
