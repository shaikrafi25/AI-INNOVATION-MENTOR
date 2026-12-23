import json
from collections import Counter, defaultdict
from pathlib import Path


# ============================================================
# AI INNOVATION MENTOR - DATASET QUALITY SELECTOR
# ============================================================

INPUT_FILE = Path("data/datasets_cleaned.json")
OUTPUT_FILE = Path("data/datasets.json")


# ============================================================
# TARGET DATASETS PER DOMAIN
# ============================================================

DOMAIN_LIMITS = {
    "Healthcare AI": 15,
    "Computer Vision": 15,
    "Natural Language Processing": 15,
    "General Machine Learning": 10,
    "Cybersecurity": 15,
    "Education": 10,
    "Generative AI": 10,
    "Agriculture": 10,
}


# ============================================================
# PRIORITY KEYWORDS
# ============================================================

PRIORITY_KEYWORDS = {

    "Healthcare AI": [
        "heart disease",
        "cardiovascular",
        "diabetes",
        "cancer",
        "breast cancer",
        "medical",
        "medical imaging",
        "clinical",
        "patient",
        "hospital",
        "health",
        "disease",
        "tumor",
        "radiology",
        "mri",
        "x-ray",
        "xray",
    ],

    "Computer Vision": [
        "image classification",
        "object detection",
        "image segmentation",
        "traffic sign",
        "face recognition",
        "computer vision",
        "image",
        "video",
        "detection",
        "recognition",
        "aerial",
        "remote sensing",
        "safety",
        "medical image",
        "plant image",
        "crop image",
    ],

    "Natural Language Processing": [
        "sentiment",
        "text classification",
        "question answering",
        "named entity",
        "ner",
        "translation",
        "summarization",
        "text",
        "language",
        "document",
        "news",
        "review",
        "information extraction",
        "semantic",
    ],

    "General Machine Learning": [
        "classification",
        "regression",
        "prediction",
        "tabular",
        "forecasting",
        "machine learning",
        "financial",
        "stock",
        "fraud",
        "sales",
        "customer",
        "housing",
        "credit",
    ],

    "Cybersecurity": [
        "intrusion",
        "network intrusion",
        "network security",
        "cybersecurity",
        "cyber security",
        "malware",
        "phishing",
        "ransomware",
        "botnet",
        "attack",
        "threat",
        "ids",
        "security",
        "vulnerability",
        "network traffic",
    ],

    "Education": [
        "student performance",
        "student",
        "education",
        "educational",
        "learning",
        "learning analytics",
        "academic",
        "exam",
        "course",
        "school",
        "university",
        "dropout",
        "knowledge tracing",
        "personalized learning",
        "course recommendation",
    ],

    "Generative AI": [
        "large language model",
        "llm",
        "language model",
        "generative",
        "generation",
        "rag",
        "retrieval augmented",
        "retrieval-augmented",
        "question answering",
        "instruction tuning",
        "instruction",
        "reasoning",
        "chatbot",
        "summarization",
        "synthetic",
        "jailbreak",
        "prompt",
    ],

    "Agriculture": [
        "agriculture",
        "agricultural",
        "crop",
        "plant",
        "plant disease",
        "crop disease",
        "pest",
        "farming",
        "soil",
        "leaf",
        "rice",
        "wheat",
        "vegetable",
        "fruit",
        "livestock",
    ],
}


# ============================================================
# BAD DATASET KEYWORDS
# ============================================================

BAD_KEYWORDS = [
    "autotrain",
    "autotree",
    "dummy",
    "example",
    "test-dataset",
    "test_dataset",
    "sample-dataset",
    "sample_dataset",
    "template",
    "evaluation",
    "mistakes",
    "toy-dataset",
    "toy_dataset",
    "benchmark-only",
    "benchmark_only",
]


# ============================================================
# PLACEHOLDER DESCRIPTION KEYWORDS
# ============================================================

PLACEHOLDER_KEYWORDS = [
    "more information needed",
    "[more information needed]",
    "information needed",
    "dataset card for dataset name",
    "this dataset card aims to be a base template",
    "base template",
    "replace this description",
    "description needed",
]


# ============================================================
# KNOWN BAD / IRRELEVANT DATASETS
# ============================================================

EXACT_BAD_NAMES = {
    "gun-object-detection",
    "vicroads-traffic-signals",
    "ru_educational_book_datasets",
    "DarkyMan/nsfw-image-classification",
}


# ============================================================
# NAME PATTERNS THAT SHOULD BE EXCLUDED
# ============================================================

BAD_NAME_PATTERNS = [
    "nsfw",
    "porn",
    "adult-content",
    "autotrain",
    "autotree",
    "dummy",
    "test_",
    "test-",
    "example-",
    "example_",
]


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_text(value):
    if value is None:
        return ""

    return str(value).strip().lower()


def get_tags_text(dataset):
    tags = dataset.get("tags", [])

    if isinstance(tags, list):
        return normalize_text(" ".join(map(str, tags)))

    return normalize_text(tags)


def get_search_text(dataset):
    fields = [
        dataset.get("name", ""),
        dataset.get("description", ""),
        dataset.get("domain", ""),
        dataset.get("task", ""),
        dataset.get("source", ""),
        get_tags_text(dataset),
    ]

    return normalize_text(" ".join(map(str, fields)))


def clean_name(name):
    if not name:
        return ""

    return str(name).strip()


# ============================================================
# DOMAIN-SPECIFIC RELEVANCE CHECK
# ============================================================

def is_domain_relevant(dataset):
    name = normalize_text(dataset.get("name"))
    description = normalize_text(dataset.get("description"))
    task = normalize_text(dataset.get("task"))
    domain = dataset.get("domain", "")

    text = " ".join([
        name,
        description,
        task,
    ])

    # --------------------------------------------------------
    # Computer Vision
    # --------------------------------------------------------

    if domain == "Computer Vision":

        if "nsfw" in text or "adult" in text:
            return False

        # Dataset should have some genuine vision signal.
        vision_terms = [
            "image",
            "object detection",
            "traffic sign",
            "face",
            "vision",
            "video",
            "segmentation",
            "detection",
            "recognition",
            "aerial",
            "medical imaging",
        ]

        if not any(term in text for term in vision_terms):
            return False

    # --------------------------------------------------------
    # Education
    # --------------------------------------------------------

    if domain == "Education":

        education_terms = [
            "student",
            "education",
            "educational",
            "learning",
            "academic",
            "exam",
            "course",
            "school",
            "university",
            "dropout",
            "knowledge tracing",
            "learning analytics",
        ]

        if not any(term in text for term in education_terms):
            return False

        # Medical imaging datasets should not be Education
        if (
            "medical imaging" in text
            and "student" not in text
            and "education" not in text
        ):
            return False

    # --------------------------------------------------------
    # Generative AI
    # --------------------------------------------------------

    if domain == "Generative AI":

        generative_terms = [
            "llm",
            "large language model",
            "language model",
            "generative",
            "generation",
            "rag",
            "retrieval",
            "question answering",
            "instruction",
            "reasoning",
            "chatbot",
            "summarization",
            "synthetic",
            "jailbreak",
            "prompt",
        ]

        if not any(term in text for term in generative_terms):
            return False

        # Agriculture-only data should not remain Generative AI
        agriculture_terms = [
            "composting",
            "regenerative farming",
            "crop disease",
            "agriculture",
            "agricultural",
            "plant disease",
        ]

        if (
            any(term in text for term in agriculture_terms)
            and not any(
                term in text
                for term in [
                    "llm",
                    "language model",
                    "rag",
                    "retrieval",
                    "question answering",
                    "generative",
                ]
            )
        ):
            return False

    # --------------------------------------------------------
    # Agriculture
    # --------------------------------------------------------

    if domain == "Agriculture":

        agriculture_terms = [
            "agriculture",
            "agricultural",
            "crop",
            "plant",
            "disease",
            "pest",
            "farming",
            "soil",
            "leaf",
            "rice",
            "wheat",
            "vegetable",
            "fruit",
        ]

        if not any(term in text for term in agriculture_terms):
            return False

    # --------------------------------------------------------
    # Cybersecurity
    # --------------------------------------------------------

    if domain == "Cybersecurity":

        security_terms = [
            "cybersecurity",
            "cyber security",
            "intrusion",
            "network security",
            "malware",
            "phishing",
            "ransomware",
            "botnet",
            "attack",
            "threat",
            "security",
            "vulnerability",
        ]

        if not any(term in text for term in security_terms):
            return False

    # --------------------------------------------------------
    # Healthcare
    # --------------------------------------------------------

    if domain == "Healthcare AI":

        healthcare_terms = [
            "medical",
            "health",
            "healthcare",
            "clinical",
            "patient",
            "hospital",
            "disease",
            "cancer",
            "diabetes",
            "heart",
            "tumor",
            "radiology",
        ]

        if not any(term in text for term in healthcare_terms):
            return False

    return True


# ============================================================
# BAD DATASET FILTER
# ============================================================

def is_bad_dataset(dataset):

    name = normalize_text(dataset.get("name"))
    description = normalize_text(dataset.get("description"))
    combined = get_search_text(dataset)

    if not name:
        return True

    # Exact bad names
    if name in {
        normalize_text(x)
        for x in EXACT_BAD_NAMES
    }:
        return True

    # Bad keywords
    for keyword in BAD_KEYWORDS:
        if keyword in combined:
            return True

    # Placeholder descriptions
    for keyword in PLACEHOLDER_KEYWORDS:
        if keyword in description:
            return True

    # Bad name patterns
    for pattern in BAD_NAME_PATTERNS:
        if pattern in name:
            return True

    # Extremely short descriptions
    if len(description) < 20:
        return True

    # Domain relevance
    if not is_domain_relevant(dataset):
        return True

    return False


# ============================================================
# TASK CORRECTION
# ============================================================

def correct_task(dataset):

    name = normalize_text(dataset.get("name"))
    description = normalize_text(dataset.get("description"))
    domain = normalize_text(dataset.get("domain"))
    original_task = normalize_text(dataset.get("task"))
    tags_text = get_tags_text(dataset)

    combined = " ".join([
        name,
        description,
        original_task,
        tags_text,
    ])

    # --------------------------------------------------------
    # Cybersecurity
    # --------------------------------------------------------

    if domain == "cybersecurity":

        if any(x in combined for x in [
            "intrusion detection",
            "network intrusion",
            "intrusion",
            "ids",
        ]):
            return "Network Intrusion Detection"

        if any(x in combined for x in [
            "malware",
            "ember",
            "ransomware",
        ]):
            return "Malware Detection"

        if "phishing" in combined:
            return "Phishing Detection"

        if any(x in combined for x in [
            "question",
            "qa",
            "text",
            "rule",
        ]):
            return "Cybersecurity Text Classification"

        return "Cybersecurity Classification"

    # --------------------------------------------------------
    # Healthcare
    # --------------------------------------------------------

    if domain == "healthcare ai":

        if any(x in combined for x in [
            "heart disease",
            "heart-disease",
            "cardiovascular",
        ]):
            return "Heart Disease Classification"

        if "diabetes" in combined:
            return "Diabetes Prediction"

        if any(x in combined for x in [
            "breast cancer",
            "cancer",
            "tumor",
        ]):
            return "Cancer Classification"

        if any(x in combined for x in [
            "medical imaging",
            "medical image",
            "x-ray",
            "xray",
            "mri",
            "ct scan",
            "radiology",
        ]):
            return "Medical Image Classification"

        if any(x in combined for x in [
            "question answering",
            "medical question",
            "medical qa",
        ]):
            return "Medical Question Answering"

        if any(x in combined for x in [
            "clinical",
            "patient",
            "hospital",
        ]):
            return "Clinical Prediction"

    # --------------------------------------------------------
    # Computer Vision
    # --------------------------------------------------------

    if domain == "computer vision":

        if any(x in combined for x in [
            "traffic sign",
            "traffic-sign",
        ]):
            return "Traffic Sign Classification"

        if any(x in combined for x in [
            "object detection",
            "object-detection",
        ]):
            return "Object Detection"

        if "segmentation" in combined:
            return "Image Segmentation"

        if any(x in combined for x in [
            "face recognition",
            "facial recognition",
        ]):
            return "Face Recognition"

        if any(x in combined for x in [
            "image classification",
            "image-classification",
        ]):
            return "Image Classification"

        if "image" in combined:
            return "Image Classification"

        return "Computer Vision"

    # --------------------------------------------------------
    # NLP
    # --------------------------------------------------------

    if domain == "natural language processing":

        if "sentiment" in combined:
            return "Sentiment Analysis"

        if any(x in combined for x in [
            "question answering",
            "question-answering",
        ]):
            return "Question Answering"

        if any(x in combined for x in [
            "named entity",
            "ner",
        ]):
            return "Named Entity Recognition"

        if any(x in combined for x in [
            "translation",
            "machine translation",
        ]):
            return "Machine Translation"

        if "summarization" in combined:
            return "Text Summarization"

        if any(x in combined for x in [
            "text classification",
            "text-classification",
        ]):
            return "Text Classification"

        if "review" in combined:
            return "Sentiment Analysis"

        if "news" in combined:
            return "Text Classification"

        return "Text Classification"

    # --------------------------------------------------------
    # Education
    # --------------------------------------------------------

    if domain == "education":

        if any(x in combined for x in [
            "student performance",
            "exam performance",
        ]):
            return "Student Performance Prediction"

        if "dropout" in combined:
            return "Student Dropout Prediction"

        if "learning analytics" in combined:
            return "Learning Analytics"

        if "course recommendation" in combined:
            return "Course Recommendation"

        if "knowledge tracing" in combined:
            return "Knowledge Tracing"

        if "question answering" in combined:
            return "Educational Question Answering"

        return "Educational Data Analysis"

    # --------------------------------------------------------
    # Agriculture
    # --------------------------------------------------------

    if domain == "agriculture":

        if any(x in combined for x in [
            "crop disease",
            "plant disease",
            "leaf disease",
        ]):
            return "Plant Disease Classification"

        if any(x in combined for x in [
            "pest",
            "crop pest",
        ]):
            return "Crop Pest Detection"

        return "Agricultural Data Analysis"

    # --------------------------------------------------------
    # Generative AI
    # --------------------------------------------------------

    if domain == "generative ai":

        if any(x in combined for x in [
            "jailbreak",
            "prompt",
            "safety",
        ]):
            return "LLM Safety Classification"

        if any(x in combined for x in [
            "rag",
            "retrieval augmented",
            "retrieval-augmented",
        ]):
            return "Retrieval-Augmented Generation"

        if any(x in combined for x in [
            "question answering",
            "question-answering",
        ]):
            return "Question Answering"

        if "summarization" in combined:
            return "Text Summarization"

        if any(x in combined for x in [
            "text generation",
            "language model",
            "llm",
            "generation",
        ]):
            return "Text Generation"

        if "reasoning" in combined:
            return "LLM Reasoning"

        return "Generative AI"

    # --------------------------------------------------------
    # General Machine Learning
    # --------------------------------------------------------

    if any(x in combined for x in [
        "regression",
    ]):
        return "Regression"

    if any(x in combined for x in [
        "classification",
    ]):
        return "Classification"

    if any(x in combined for x in [
        "forecasting",
    ]):
        return "Forecasting"

    if any(x in combined for x in [
        "prediction",
    ]):
        return "Prediction"

    # Hugging Face tags
    if "image-classification" in tags_text:
        return "Image Classification"

    if "object-detection" in tags_text:
        return "Object Detection"

    if "text-classification" in tags_text:
        return "Text Classification"

    if "sentiment-analysis" in tags_text:
        return "Sentiment Analysis"

    if "question-answering" in tags_text:
        return "Question Answering"

    if "named-entity-recognition" in tags_text:
        return "Named Entity Recognition"

    if "translation" in tags_text:
        return "Machine Translation"

    if "text-generation" in tags_text:
        return "Text Generation"

    if "summarization" in tags_text:
        return "Text Summarization"

    if original_task and original_task != "general machine learning":
        return str(dataset.get("task")).strip()

    return "General Machine Learning"


# ============================================================
# QUALITY SCORE
# ============================================================

def calculate_quality_score(dataset):

    score = 0

    name = normalize_text(dataset.get("name"))
    description = normalize_text(dataset.get("description"))
    source_url = normalize_text(dataset.get("source_url"))
    source = normalize_text(dataset.get("source"))

    # Basic metadata
    if name:
        score += 10

    if len(name) >= 5:
        score += 3

    if len(description) >= 50:
        score += 10

    if len(description) >= 120:
        score += 5

    if source_url.startswith("http"):
        score += 15

    if source:
        score += 5

    # Tags
    tags = dataset.get("tags", [])

    if isinstance(tags, list):
        score += min(len(tags), 5)

    # Project usefulness
    task = normalize_text(dataset.get("task"))

    strong_tasks = [
        "classification",
        "prediction",
        "detection",
        "segmentation",
        "question answering",
        "sentiment analysis",
        "named entity recognition",
        "machine translation",
        "text generation",
        "text summarization",
        "network intrusion detection",
        "malware detection",
        "student performance prediction",
        "plant disease classification",
        "regression",
    ]

    for strong_task in strong_tasks:
        if strong_task in task:
            score += 8
            break

    return score


# ============================================================
# PROJECT RELEVANCE SCORE
# ============================================================

def calculate_relevance_score(dataset):

    domain = dataset.get("domain", "")
    text = get_search_text(dataset)

    score = 0

    keywords = PRIORITY_KEYWORDS.get(domain, [])

    for keyword in keywords:
        if keyword in text:
            score += 5

    return score


# ============================================================
# TOTAL SCORE
# ============================================================

def calculate_total_score(dataset):

    return (
        calculate_quality_score(dataset)
        + calculate_relevance_score(dataset)
    )


# ============================================================
# DEDUPLICATION
# ============================================================

def deduplicate_datasets(datasets):

    unique = {}

    for dataset in datasets:

        name = normalize_text(
            dataset.get("name")
        )

        if not name:
            continue

        if name not in unique:
            unique[name] = dataset
        else:

            old_score = calculate_total_score(
                unique[name]
            )

            new_score = calculate_total_score(
                dataset
            )

            if new_score > old_score:
                unique[name] = dataset

    return list(unique.values())


# ============================================================
# REDUCE SAME-TASK REPETITION
# ============================================================

def reduce_same_task_repetition(datasets):

    grouped = defaultdict(list)

    for dataset in datasets:

        domain = dataset.get(
            "domain",
            "General Machine Learning"
        )

        grouped[domain].append(dataset)

    final = []

    # Maximum number of datasets with identical task
    MAX_SAME_TASK = 5

    for domain, items in grouped.items():

        items.sort(
            key=calculate_total_score,
            reverse=True
        )

        task_counts = Counter()

        for dataset in items:

            task = normalize_text(
                dataset.get("task")
            )

            if task_counts[task] >= MAX_SAME_TASK:
                continue

            final.append(dataset)

            task_counts[task] += 1

    return final


# ============================================================
# CONVERT TO FINAL SCHEMA
# ============================================================

def convert_dataset(dataset):

    return {
        "name": clean_name(
            dataset.get("name")
        ),

        "description": str(
            dataset.get(
                "description",
                ""
            )
        ).strip(),

        "domain": dataset.get(
            "domain",
            "General Machine Learning"
        ),

        "task": correct_task(dataset),

        "source": str(
            dataset.get(
                "source",
                "Hugging Face"
            )
        ).strip(),

        "source_url": str(
            dataset.get(
                "source_url",
                ""
            )
        ).strip(),

        "tags": dataset.get(
            "tags",
            []
        ),
    }


# ============================================================
# MAIN
# ============================================================

def select_datasets():

    print("=" * 70)
    print("AI INNOVATION MENTOR - DATASET QUALITY SELECTOR")
    print("=" * 70)

    # --------------------------------------------------------
    # Load input
    # --------------------------------------------------------

    if not INPUT_FILE.exists():

        print(
            f"[ERROR] Input file not found: "
            f"{INPUT_FILE}"
        )

        return

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        datasets = json.load(file)

    print(
        f"[INPUT] Clean datasets loaded: "
        f"{len(datasets)}"
    )

    # --------------------------------------------------------
    # Filter
    # --------------------------------------------------------

    quality_candidates = []

    removed_bad = 0
    removed_name = 0
    removed_url = 0

    for dataset in datasets:

        if is_bad_dataset(dataset):

            removed_bad += 1

            continue

        if not dataset.get("name"):

            removed_name += 1

            continue

        source_url = normalize_text(
            dataset.get("source_url")
        )

        if not source_url.startswith("http"):

            removed_url += 1

            continue

        dataset["_score"] = (
            calculate_total_score(dataset)
        )

        quality_candidates.append(dataset)

    print(
        f"[FILTER] Quality candidates: "
        f"{len(quality_candidates)}"
    )

    print(
        f"[FILTER] Removed bad/template: "
        f"{removed_bad}"
    )

    print(
        f"[FILTER] Removed missing name: "
        f"{removed_name}"
    )

    print(
        f"[FILTER] Removed missing source URL: "
        f"{removed_url}"
    )

    # --------------------------------------------------------
    # Group by domain
    # --------------------------------------------------------

    grouped = defaultdict(list)

    for dataset in quality_candidates:

        domain = dataset.get(
            "domain",
            "General Machine Learning"
        )

        grouped[domain].append(dataset)

    # --------------------------------------------------------
    # Select
    # --------------------------------------------------------

    selected = []

    for domain, limit in DOMAIN_LIMITS.items():

        candidates = grouped.get(
            domain,
            []
        )

        candidates.sort(
            key=calculate_total_score,
            reverse=True
        )

        domain_selected = candidates[:limit]

        print(
            f"[SELECT] {domain:<32} "
            f"{len(domain_selected):>2} / {limit}"
        )

        selected.extend(domain_selected)

    # --------------------------------------------------------
    # Deduplicate
    # --------------------------------------------------------

    selected = deduplicate_datasets(
        selected
    )

    # --------------------------------------------------------
    # Reduce repeated tasks
    # --------------------------------------------------------

    selected = reduce_same_task_repetition(
        selected
    )

    # --------------------------------------------------------
    # Convert
    # --------------------------------------------------------

    final_datasets = [
        convert_dataset(dataset)
        for dataset in selected
    ]

    # --------------------------------------------------------
    # Final deduplication
    # --------------------------------------------------------

    final_datasets = deduplicate_datasets(
        final_datasets
    )

    # --------------------------------------------------------
    # Sort
    # --------------------------------------------------------

    final_datasets.sort(
        key=lambda x: (
            x.get("domain", ""),
            x.get("task", ""),
            x.get("name", "").lower()
        )
    )

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            final_datasets,
            file,
            indent=2,
            ensure_ascii=False
        )

    # --------------------------------------------------------
    # Report
    # --------------------------------------------------------

    distribution = Counter(
        dataset.get("domain")
        for dataset in final_datasets
    )

    print()
    print("=" * 70)
    print("DATASET SELECTION COMPLETED")
    print("=" * 70)

    print(
        f"Input cleaned datasets : "
        f"{len(datasets)}"
    )

    print(
        f"Final datasets         : "
        f"{len(final_datasets)}"
    )

    print()
    print("FINAL DOMAIN DISTRIBUTION")
    print("-" * 40)

    for domain in DOMAIN_LIMITS:

        print(
            f"{domain:<32} "
            f"{distribution.get(domain, 0)}"
        )

    print()
    print(
        f"Output file: {OUTPUT_FILE}"
    )

    print()
    print("IMPORTANT:")
    print(
        "Review data\\datasets.json before "
        "importing into MongoDB."
    )

    print("=" * 70)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    select_datasets()