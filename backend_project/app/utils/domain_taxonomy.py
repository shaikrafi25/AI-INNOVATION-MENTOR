# app/utils/domain_taxonomy.py

"""
Canonical Domain Taxonomy, Alias Normalization, and Domain Detection
for AI Innovation Mentor.

Centralizes:
- Canonical domain taxonomy
- Alias mapping (casing, underscores, abbreviations)
- ChromaDB metadata domain mappings
- Deterministic signal detection
- Robust fallback to 'General AI'
"""

import re
import logging
from typing import Optional, List, Dict, Tuple, Any

logger = logging.getLogger("app.utils.domain_taxonomy")

CANONICAL_DOMAINS: List[str] = [
    "Computer Vision",
    "Natural Language Processing",
    "LLM / RAG",
    "Generative AI",
    "Healthcare / Medical AI",
    "Agriculture",
    "Machine Learning",
    "Deep Learning",
    "Cybersecurity",
    "Education",
    "Robotics",
    "Time Series",
    "Recommendation Systems",
    "Speech / Audio",
    "Explainable AI",
    "General AI",
]

def _clean_str(s: str) -> str:
    """Normalize string for alias comparison: lowercase, no symbols, single spaced."""
    s = s.lower().replace("_", " ").replace("-", " ").replace("/", " ")
    return re.sub(r"\s+", " ", s).strip()

# Base alias definitions
_RAW_ALIASES: Dict[str, str] = {
    # Computer Vision
    "computer vision": "Computer Vision",
    "cv": "Computer Vision",
    "vision": "Computer Vision",
    "image processing": "Computer Vision",
    "image classification": "Computer Vision",
    "object detection": "Computer Vision",
    "image segmentation": "Computer Vision",
    "visual recognition": "Computer Vision",

    # Natural Language Processing
    "natural language processing": "Natural Language Processing",
    "nlp": "Natural Language Processing",
    "text processing": "Natural Language Processing",
    "text classification": "Natural Language Processing",

    # LLM / RAG
    "llm rag": "LLM / RAG",
    "llm": "LLM / RAG",
    "rag": "LLM / RAG",
    "retrieval augmented generation": "LLM / RAG",
    "retrieval-augmented generation": "LLM / RAG",
    "large language models": "LLM / RAG",
    "large language model": "LLM / RAG",

    # Generative AI
    "generative ai": "Generative AI",
    "generative artificial intelligence": "Generative AI",
    "genai": "Generative AI",
    "gen ai": "Generative AI",

    # Healthcare / Medical AI
    "healthcare medical ai": "Healthcare / Medical AI",
    "healthcare ai": "Healthcare / Medical AI",
    "healthcare": "Healthcare / Medical AI",
    "medical ai": "Healthcare / Medical AI",
    "medical": "Healthcare / Medical AI",
    "health ai": "Healthcare / Medical AI",
    "artificial intelligence healthcare": "Healthcare / Medical AI",

    # Agriculture
    "agriculture": "Agriculture",
    "agritech": "Agriculture",
    "agricultural ai": "Agriculture",
    "farming": "Agriculture",
    "crop disease": "Agriculture",

    # Machine Learning
    "machine learning": "Machine Learning",
    "ml": "Machine Learning",
    "general machine learning": "Machine Learning",

    # Deep Learning
    "deep learning": "Deep Learning",
    "dl": "Deep Learning",
    "neural networks": "Deep Learning",

    # Cybersecurity
    "cybersecurity": "Cybersecurity",
    "cybersecurity ai": "Cybersecurity",
    "cyber security": "Cybersecurity",
    "security": "Cybersecurity",

    # Education
    "education": "Education",
    "education ai": "Education",
    "edtech": "Education",

    # Robotics
    "robotics": "Robotics",
    "robotics ai": "Robotics",
    "autonomous systems": "Robotics",

    # Time Series
    "time series": "Time Series",
    "time series forecasting": "Time Series",
    "forecasting": "Time Series",

    # Recommendation Systems
    "recommendation systems": "Recommendation Systems",
    "recommender systems": "Recommendation Systems",
    "recommendation": "Recommendation Systems",

    # Speech / Audio
    "speech audio": "Speech / Audio",
    "speech": "Speech / Audio",
    "audio": "Speech / Audio",
    "speech recognition": "Speech / Audio",

    # Explainable AI
    "explainable ai": "Explainable AI",
    "explainable artificial intelligence": "Explainable AI",
    "xai": "Explainable AI",

    # General AI
    "general ai": "General AI",
    "general aiml": "General AI",
    "general ai ml": "General AI",
    "artificial intelligence": "General AI",
    "ai": "General AI",
}

# Build unified alias lookup
DOMAIN_ALIASES: Dict[str, str] = {_clean_str(k): v for k, v in _RAW_ALIASES.items()}
for c in CANONICAL_DOMAINS:
    DOMAIN_ALIASES[_clean_str(c)] = c

# Map canonical domains to the concrete metadata strings present in ChromaDB
CHROMADB_DOMAIN_MAP: Dict[str, List[str]] = {
    "Computer Vision": ["Computer Vision", "computer vision", "Computer_Vision"],
    "Natural Language Processing": ["Natural Language Processing", "natural language processing"],
    "LLM / RAG": [
        "LLM / RAG",
        "LLM_RAG",
        "retrieval augmented generation",
        "large language models",
        "generative artificial intelligence",
        "Generative AI",
    ],
    "Generative AI": [
        "Generative AI",
        "generative artificial intelligence",
        "large language models",
        "retrieval augmented generation",
        "LLM_RAG",
    ],
    "Healthcare / Medical AI": [
        "Healthcare / Medical AI",
        "Healthcare_Medical_AI",
        "Healthcare AI",
        "artificial intelligence healthcare",
    ],
    "Agriculture": ["Agriculture"],
    "Machine Learning": ["Machine Learning", "machine learning", "General Machine Learning"],
    "Deep Learning": ["Deep Learning", "deep learning"],
    "Explainable AI": ["Explainable AI", "explainable artificial intelligence"],
    "Cybersecurity": ["Cybersecurity", "Cybersecurity AI"],
    "Education": ["Education", "Education AI"],
    "Robotics": ["Robotics"],
    "Time Series": ["Time Series"],
    "Recommendation Systems": ["Recommendation Systems"],
    "Speech / Audio": ["Speech / Audio"],
    "General AI": ["General AI", "artificial intelligence"],
}

# Deterministic pattern signals (regex patterns mapped to canonical domain)
_DETERMINISTIC_SIGNALS: List[Tuple[re.Pattern, str, int]] = [
    # (pattern, canonical_domain, priority_weight)
    # Agriculture
    (re.compile(r"\b(crop|crops|leaf|leaves|plant\s*disease|farming|harvest|soil|pest|pesticide|agritech|agricultural)\b", re.IGNORECASE), "Agriculture", 10),

    # LLM / RAG
    (re.compile(r"\b(rag|retrieval\s*augmented|retrieval-augmented|chatbot|question\s*answering|llm|large\s*language\s*model|prompt\s*engineering)\b", re.IGNORECASE), "LLM / RAG", 10),

    # Healthcare / Medical AI
    (re.compile(r"\b(mri|ct\s*scan|tumor|hemorrhage|cancer|clinical|patient|hospital|medical|biomedical|disease\s*diagnosis|eeg|ecg|health\s*monitoring)\b", re.IGNORECASE), "Healthcare / Medical AI", 9),

    # Computer Vision
    (re.compile(r"\b(computer\s*vision|image\s*classification|object\s*detection|segmentation|yolo|resnet|cnn|vision\s*transformer|vit|face\s*recognition|optical|camera|video\s*analysis)\b", re.IGNORECASE), "Computer Vision", 8),

    # Cybersecurity
    (re.compile(r"\b(cybersecurity|cyber\s*security|malware|intrusion\s*detection|phishing|network\s*attack|ddos|vulnerability|firewall|ransomware)\b", re.IGNORECASE), "Cybersecurity", 9),

    # Education
    (re.compile(r"\b(student\s*performance|education|e-learning|learning\s*recommendation|academic|classroom|student\s*grading|course\s*recommendation)\b", re.IGNORECASE), "Education", 9),

    # Time Series
    (re.compile(r"\b(time\s*series|forecasting|stock\s*prediction|weather\s*forecast|sensor\s*forecasting)\b", re.IGNORECASE), "Time Series", 8),

    # Natural Language Processing
    (re.compile(r"\b(nlp|natural\s*language|sentiment\s*analysis|named\s*entity|ner|text\s*summarization|machine\s*translation|bert|tokeniz)\b", re.IGNORECASE), "Natural Language Processing", 8),

    # Recommendation Systems
    (re.compile(r"\b(recommendation\s*system|recommender|collaborative\s*filtering|personalized\s*recommendation)\b", re.IGNORECASE), "Recommendation Systems", 8),

    # Speech / Audio
    (re.compile(r"\b(speech\s*recognition|audio\s*processing|voice\s*assistant|asr|speech-to-text|text-to-speech)\b", re.IGNORECASE), "Speech / Audio", 8),

    # Robotics
    (re.compile(r"\b(robotics|robot|autonomous\s*vehicle|drone|quadcopter|uav|manipulator|slam)\b", re.IGNORECASE), "Robotics", 8),
]


def normalize_domain(domain_str: Optional[str]) -> Optional[str]:
    """
    Normalize any raw domain string into its canonical representation.
    Handles casing, underscores, hyphens, and aliases.
    Returns None if the string cannot be reliably mapped.
    """
    if not domain_str or not isinstance(domain_str, str):
        return None
    cleaned = domain_str.strip()
    if not cleaned:
        return None
    if cleaned in CANONICAL_DOMAINS:
        return cleaned
    lookup = _clean_str(cleaned)
    return DOMAIN_ALIASES.get(lookup)


def get_chromadb_domain_filter(canonical_domain: str) -> List[str]:
    """
    Return the list of domain strings to search in ChromaDB for a given canonical domain.
    """
    return CHROMADB_DOMAIN_MAP.get(canonical_domain, [canonical_domain])


def detect_domain_from_text(title: str, description: str) -> Optional[str]:
    """
    Detect project domain deterministically using high-confidence keyword signals.
    Returns canonical domain if unambiguous match found, else None.
    """
    combined_text = f"{title} {description}"
    scores: Dict[str, int] = {}

    for pattern, domain, weight in _DETERMINISTIC_SIGNALS:
        matches = len(pattern.findall(combined_text))
        if matches > 0:
            scores[domain] = scores.get(domain, 0) + (matches * weight)

    if not scores:
        return None

    # Sort domains by score descending
    sorted_domains = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    best_domain, best_score = sorted_domains[0]

    # If top score is sufficiently high (>= 8)
    if best_score >= 8:
        return best_domain

    return None


async def resolve_project_domain(
    title: str,
    description: str,
    supplied_domain: Optional[str] = None,
    llm_service: Any = None,
) -> Tuple[str, str, bool]:
    """
    Resolves the canonical domain for a project idea.

    Resolution strategy:
    1. If supplied_domain is provided and recognized -> normalize and return (source='supplied', gemini_called=False).
    2. Deterministic rule signals -> if high confidence, return (source='deterministic_rule', gemini_called=False).
    3. Gemini LLM classification -> if llm_service provided and needed, call Gemini.
    4. Fallback -> return ('General AI', 'fallback_default', False).

    Returns:
        (canonical_domain, domain_source, was_gemini_called)
    """
    # 1. Respect explicitly supplied domain
    if supplied_domain and isinstance(supplied_domain, str) and supplied_domain.strip():
        normalized = normalize_domain(supplied_domain)
        if normalized:
            logger.info("Using normalized supplied domain: %s (from '%s')", normalized, supplied_domain)
            return normalized, "supplied", False
        else:
            logger.warning("Supplied domain '%s' was unknown; falling back to detection.", supplied_domain)

    # 2. Deterministic signal detection
    deterministic_match = detect_domain_from_text(title, description)
    if deterministic_match:
        logger.info("Deterministically detected domain: %s for '%s'", deterministic_match, title)
        return deterministic_match, "deterministic_rule", False

    # 3. Gemini LLM classification
    was_gemini_called = False
    if llm_service is not None:
        try:
            logger.info("Calling Gemini for domain classification of project: %s", title)
            was_gemini_called = True
            domains_list = "\n".join(f"- {d}" for d in CANONICAL_DOMAINS)
            prompt = f"""You are a domain classifier for an engineering student AI project recommendation system.
Classify the following project into exactly ONE primary domain from this canonical list:

{domains_list}

Project Title:
{title}

Project Description:
{description}

Return ONLY valid JSON:
{{
  "domain": "one domain from the list",
  "confidence": "high|medium|low"
}}
"""
            response_text = await llm_service.generate(prompt)
            if response_text and not response_text.startswith("Error:"):
                import json
                cleaned = response_text.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
                if cleaned.endswith("```"):
                    cleaned = cleaned.rsplit("```", 1)[0]
                parsed = json.loads(cleaned.strip())
                gemini_domain = parsed.get("domain")
                normalized_gemini = normalize_domain(gemini_domain)
                if normalized_gemini:
                    logger.info("Gemini classified domain as: %s", normalized_gemini)
                    return normalized_gemini, "gemini_detected", True
        except Exception as e:
            logger.warning("Gemini domain classification failed: %s", e)

    # 4. Safe fallback
    logger.info("Low-confidence/fallback domain resolution: returning 'General AI'")
    return "General AI", "fallback_default", was_gemini_called
