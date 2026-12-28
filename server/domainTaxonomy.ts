export const CANONICAL_DOMAINS: string[] = [
  'Computer Vision',
  'Natural Language Processing',
  'LLM / RAG',
  'Generative AI',
  'Healthcare / Medical AI',
  'Agriculture',
  'Machine Learning',
  'Deep Learning',
  'Cybersecurity',
  'Education',
  'Robotics',
  'Time Series',
  'Recommendation Systems',
  'Speech / Audio',
  'Explainable AI',
  'General AI',
]

function cleanStr(s: string): string {
  return s
    .toLowerCase()
    .replaceAll('_', ' ')
    .replaceAll('-', ' ')
    .replaceAll('/', ' ')
    .replace(/\s+/g, ' ')
    .trim()
}

const RAW_ALIASES: Record<string, string> = {
  'computer vision': 'Computer Vision',
  cv: 'Computer Vision',
  vision: 'Computer Vision',
  'image processing': 'Computer Vision',
  'image classification': 'Computer Vision',
  'object detection': 'Computer Vision',
  'image segmentation': 'Computer Vision',
  'visual recognition': 'Computer Vision',

  'natural language processing': 'Natural Language Processing',
  nlp: 'Natural Language Processing',
  'text processing': 'Natural Language Processing',
  'text classification': 'Natural Language Processing',

  'llm rag': 'LLM / RAG',
  llm: 'LLM / RAG',
  rag: 'LLM / RAG',
  'retrieval augmented generation': 'LLM / RAG',
  'retrieval-augmented generation': 'LLM / RAG',
  'large language models': 'LLM / RAG',
  'large language model': 'LLM / RAG',

  'generative ai': 'Generative AI',
  'generative artificial intelligence': 'Generative AI',
  genai: 'Generative AI',
  'gen ai': 'Generative AI',

  'healthcare medical ai': 'Healthcare / Medical AI',
  'healthcare ai': 'Healthcare / Medical AI',
  healthcare: 'Healthcare / Medical AI',
  'medical ai': 'Healthcare / Medical AI',
  medical: 'Healthcare / Medical AI',
  'health ai': 'Healthcare / Medical AI',
  'artificial intelligence healthcare': 'Healthcare / Medical AI',

  agriculture: 'Agriculture',
  agritech: 'Agriculture',
  'agricultural ai': 'Agriculture',
  farming: 'Agriculture',
  'crop disease': 'Agriculture',

  'machine learning': 'Machine Learning',
  ml: 'Machine Learning',
  'general machine learning': 'Machine Learning',

  'deep learning': 'Deep Learning',
  dl: 'Deep Learning',
  'neural networks': 'Deep Learning',

  cybersecurity: 'Cybersecurity',
  'cybersecurity ai': 'Cybersecurity',
  'cyber security': 'Cybersecurity',
  security: 'Cybersecurity',

  education: 'Education',
  'education ai': 'Education',
  edtech: 'Education',

  robotics: 'Robotics',
  'robotics ai': 'Robotics',
  'autonomous systems': 'Robotics',

  'time series': 'Time Series',
  'time series forecasting': 'Time Series',
  forecasting: 'Time Series',

  'recommendation systems': 'Recommendation Systems',
  'recommender systems': 'Recommendation Systems',
  recommendation: 'Recommendation Systems',

  'speech audio': 'Speech / Audio',
  speech: 'Speech / Audio',
  audio: 'Speech / Audio',
  'speech recognition': 'Speech / Audio',

  'explainable ai': 'Explainable AI',
  'explainable artificial intelligence': 'Explainable AI',
  xai: 'Explainable AI',

  'general ai': 'General AI',
  'general aiml': 'General AI',
  'general ai ml': 'General AI',
  'artificial intelligence': 'General AI',
  ai: 'General AI',
}

const DOMAIN_ALIASES: Record<string, string> = {}
for (const [k, v] of Object.entries(RAW_ALIASES)) {
  DOMAIN_ALIASES[cleanStr(k)] = v
}
for (const c of CANONICAL_DOMAINS) {
  DOMAIN_ALIASES[cleanStr(c)] = c
}

export const DOMAIN_FILTER_MAP: Record<string, string[]> = {
  'Computer Vision': ['Computer Vision', 'computer vision', 'Computer_Vision'],
  'Natural Language Processing': ['Natural Language Processing', 'natural language processing'],
  'LLM / RAG': [
    'LLM / RAG',
    'LLM_RAG',
    'retrieval augmented generation',
    'large language models',
    'generative artificial intelligence',
    'Generative AI',
  ],
  'Generative AI': [
    'Generative AI',
    'generative artificial intelligence',
    'large language models',
    'retrieval augmented generation',
    'LLM_RAG',
  ],
  'Healthcare / Medical AI': [
    'Healthcare / Medical AI',
    'Healthcare_Medical_AI',
    'Healthcare AI',
    'artificial intelligence healthcare',
  ],
  Agriculture: ['Agriculture'],
  'Machine Learning': ['Machine Learning', 'machine learning', 'General Machine Learning'],
  'Deep Learning': ['Deep Learning', 'deep learning'],
  'Explainable AI': ['Explainable AI', 'explainable artificial intelligence'],
  Cybersecurity: ['Cybersecurity', 'Cybersecurity AI'],
  Education: ['Education', 'Education AI'],
  Robotics: ['Robotics'],
  'Time Series': ['Time Series'],
  'Recommendation Systems': ['Recommendation Systems'],
  'Speech / Audio': ['Speech / Audio'],
  'General AI': ['General AI', 'artificial intelligence'],
}

const DETERMINISTIC_SIGNALS: Array<[RegExp, string, number]> = [
  [/\b(crop|crops|leaf|leaves|plant\s*disease|farming|harvest|soil|pest|pesticide|agritech|agricultural)\b/gi, 'Agriculture', 10],
  [/\b(rag|retrieval\s*augmented|retrieval-augmented|chatbot|question\s*answering|llm|large\s*language\s*model|prompt\s*engineering)\b/gi, 'LLM / RAG', 10],
  [/\b(mri|ct\s*scan|tumor|hemorrhage|cancer|clinical|patient|hospital|medical|biomedical|disease\s*diagnosis|eeg|ecg|health\s*monitoring|heart\s*disease)\b/gi, 'Healthcare / Medical AI', 9],
  [/\b(computer\s*vision|image\s*classification|object\s*detection|segmentation|yolo|resnet|cnn|vision\s*transformer|vit|face\s*recognition|optical|camera|video\s*analysis)\b/gi, 'Computer Vision', 8],
  [/\b(cybersecurity|cyber\s*security|malware|intrusion\s*detection|phishing|network\s*attack|ddos|vulnerability|firewall|ransomware)\b/gi, 'Cybersecurity', 9],
  [/\b(student\s*performance|education|e-learning|learning\s*recommendation|academic|classroom|student\s*grading|course\s*recommendation)\b/gi, 'Education', 9],
  [/\b(time\s*series|forecasting|stock\s*prediction|weather\s*forecast|sensor\s*forecasting)\b/gi, 'Time Series', 8],
  [/\b(nlp|natural\s*language|sentiment\s*analysis|named\s*entity|ner|text\s*summarization|machine\s*translation|bert|tokeniz)\b/gi, 'Natural Language Processing', 8],
  [/\b(recommendation\s*system|recommender|collaborative\s*filtering|personalized\s*recommendation)\b/gi, 'Recommendation Systems', 8],
  [/\b(speech\s*recognition|audio\s*processing|voice\s*assistant|asr|speech-to-text|text-to-speech)\b/gi, 'Speech / Audio', 8],
  [/\b(robotics|robot|autonomous\s*vehicle|drone|quadcopter|uav|manipulator|slam)\b/gi, 'Robotics', 8],
]

export function normalizeDomain(domainStr?: string | null): string | null {
  if (!domainStr || typeof domainStr !== 'string') return null
  const cleaned = domainStr.trim()
  if (!cleaned) return null
  if (CANONICAL_DOMAINS.includes(cleaned)) return cleaned
  return DOMAIN_ALIASES[cleanStr(cleaned)] ?? null
}

export function getDomainFilter(canonicalDomain: string): string[] {
  return DOMAIN_FILTER_MAP[canonicalDomain] ?? [canonicalDomain]
}

export function detectDomainFromText(title: string, description: string): string | null {
  const combinedText = `${title} ${description}`
  const scores: Record<string, number> = {}

  for (const [pattern, domain, weight] of DETERMINISTIC_SIGNALS) {
    const matches = combinedText.match(pattern)
    if (matches && matches.length > 0) {
      scores[domain] = (scores[domain] ?? 0) + matches.length * weight
    }
  }

  const entries = Object.entries(scores)
  if (entries.length === 0) return null
  entries.sort((a, b) => b[1] - a[1])
  const [bestDomain, bestScore] = entries[0]
  return bestScore >= 8 ? bestDomain : null
}

export function stripMarkdownFences(text: string): string {
  let cleaned = text.trim()
  if (cleaned.startsWith('```')) {
    const nl = cleaned.indexOf('\n')
    cleaned = nl !== -1 ? cleaned.slice(nl + 1) : cleaned.slice(3)
  }
  if (cleaned.endsWith('```')) {
    const lastFence = cleaned.lastIndexOf('```')
    cleaned = cleaned.slice(0, lastFence)
  }
  return cleaned.trim()
}

export async function resolveProjectDomain(params: {
  title: string
  description: string
  suppliedDomain?: string | null
  classifyWithGemini?: (prompt: string) => Promise<string | null>
}): Promise<{ domain: string; source: string; geminiCalled: boolean }> {
  const { title, description, suppliedDomain, classifyWithGemini } = params

  if (suppliedDomain && suppliedDomain.trim()) {
    const normalized = normalizeDomain(suppliedDomain)
    if (normalized) {
      return { domain: normalized, source: 'supplied', geminiCalled: false }
    }
  }

  const deterministic = detectDomainFromText(title, description)
  if (deterministic) {
    return { domain: deterministic, source: 'deterministic_rule', geminiCalled: false }
  }

  let geminiCalled = false
  if (classifyWithGemini) {
    try {
      geminiCalled = true
      const domainsList = CANONICAL_DOMAINS.map((d) => `- ${d}`).join('\n')
      const prompt = `You are a domain classifier for an engineering student AI project recommendation system.
Classify the following project into exactly ONE primary domain from this canonical list:

${domainsList}

Project Title:
${title}

Project Description:
${description}

Return ONLY valid JSON:
{
  "domain": "one domain from the list",
  "confidence": "high|medium|low"
}`
      const text = await classifyWithGemini(prompt)
      if (text) {
        const parsed = JSON.parse(stripMarkdownFences(text))
        const norm = normalizeDomain(parsed?.domain)
        if (norm) {
          return { domain: norm, source: 'gemini_detected', geminiCalled: true }
        }
      }
    } catch (err: any) {
      const errType = err?.errorType || err?.name || 'Error'
      console.warn(`[domainTaxonomy] Gemini classification skipped (${errType}); using fallback domain.`)
    }
  }

  return { domain: 'General AI', source: 'fallback_default', geminiCalled }
}
