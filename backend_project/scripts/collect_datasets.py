import json
import requests
from pathlib import Path


# ============================================================
# AI INNOVATION MENTOR
# Automated Dataset Collector - Step 1
# ============================================================

OUTPUT_FILE = Path("data/datasets_collected.json")

HF_API_URL = "https://huggingface.co/api/datasets"


# ------------------------------------------------------------
# Dataset search categories
# ------------------------------------------------------------

SEARCH_QUERIES = [
    "heart disease",
    "healthcare",
    "medical",
    "diabetes",
    "cancer",
    "medical imaging",

    "computer vision",
    "image classification",
    "object detection",
    "traffic sign",

    "cybersecurity",
    "intrusion detection",
    "network security",
    "malware",

    "natural language processing",
    "sentiment analysis",
    "text classification",
    "question answering",

    "education",
    "student performance",
    "learning analytics",

    "agriculture",
    "plant disease",
    "crop disease",

    "machine learning",
    "classification",
    "regression",

    "retrieval augmented generation",
    "question answering",
    "documents",
]


# ------------------------------------------------------------
# Domain classification
# ------------------------------------------------------------

DOMAIN_KEYWORDS = {
    "Healthcare AI": [
        "health",
        "healthcare",
        "medical",
        "medicine",
        "disease",
        "diabetes",
        "cancer",
        "clinical",
        "patient",
        "hospital",
        "heart",
        "brain",
        "radiology",
        "xray",
        "mri",
        "pathology",
    ],

    "Computer Vision": [
        "image",
        "images",
        "vision",
        "object detection",
        "face",
        "traffic sign",
        "video",
        "segmentation",
        "ocr",
    ],

    "Cybersecurity": [
        "cyber",
        "security",
        "intrusion",
        "network attack",
        "malware",
        "phishing",
        "botnet",
        "ddos",
    ],

    "Natural Language Processing": [
        "text",
        "language",
        "nlp",
        "sentiment",
        "question answering",
        "named entity",
        "news",
        "spam",
        "translation",
        "document",
    ],

    "Education": [
        "student",
        "education",
        "learning",
        "school",
        "academic",
        "course",
        "learner",
    ],

    "Agriculture": [
        "agriculture",
        "agricultural",
        "crop",
        "plant",
        "leaf",
        "farming",
        "soil",
    ],

    "Generative AI": [
        "llm",
        "large language model",
        "generative",
        "rag",
        "retrieval augmented",
        "instruction",
        "chatbot",
    ],
}


# ------------------------------------------------------------
# Task detection
# ------------------------------------------------------------

TASK_KEYWORDS = {
    "Image Classification": [
        "image classification",
        "image",
        "classification",
    ],

    "Object Detection": [
        "object detection",
        "detection",
        "bounding box",
    ],

    "Image Segmentation": [
        "segmentation",
        "semantic segmentation",
        "instance segmentation",
    ],

    "Text Classification": [
        "text classification",
        "sentiment",
        "spam",
        "topic classification",
    ],

    "Question Answering": [
        "question answering",
        "question-answering",
        "qa dataset",
    ],

    "Regression": [
        "regression",
        "prediction",
        "forecasting",
    ],

    "Network Intrusion Detection": [
        "intrusion detection",
        "network intrusion",
        "cyber attack",
    ],

    "Medical Diagnosis": [
        "disease",
        "diagnosis",
        "clinical",
        "medical diagnosis",
    ],

    "Speech Recognition": [
        "speech",
        "audio",
        "voice",
        "automatic speech recognition",
    ],
}


# ------------------------------------------------------------
# Utility functions
# ------------------------------------------------------------

def clean_text(value):
    if not value:
        return ""

    if isinstance(value, str):
        return value.strip()

    return str(value).strip()


def detect_domain(text):
    text = text.lower()

    scores = {}

    for domain, keywords in DOMAIN_KEYWORDS.items():
        score = 0

        for keyword in keywords:
            if keyword.lower() in text:
                score += 1

        scores[domain] = score

    best_domain = max(scores, key=scores.get)

    if scores[best_domain] == 0:
        return "General Machine Learning"

    return best_domain


def detect_task(text):
    text = text.lower()

    scores = {}

    for task, keywords in TASK_KEYWORDS.items():
        score = 0

        for keyword in keywords:
            if keyword.lower() in text:
                score += 1

        scores[task] = score

    best_task = max(scores, key=scores.get)

    if scores[best_task] == 0:
        return "General Machine Learning"

    return best_task


# ------------------------------------------------------------
# Search Hugging Face
# ------------------------------------------------------------

def search_huggingface(query, limit=20):

    params = {
        "search": query,
        "limit": limit,
    }

    try:
        response = requests.get(
            HF_API_URL,
            params=params,
            timeout=30,
        )

        response.raise_for_status()

        return response.json()

    except Exception as e:
        print(
            f"[ERROR] Hugging Face search failed "
            f"for '{query}': {e}"
        )

        return []


# ------------------------------------------------------------
# Convert Hugging Face result
# ------------------------------------------------------------

def convert_dataset(dataset, query):

    dataset_id = clean_text(
        dataset.get("id")
    )

    description = clean_text(
        dataset.get("description")
    )

    tags = dataset.get("tags", [])

    if not isinstance(tags, list):
        tags = []

    tag_text = " ".join(
        clean_text(tag)
        for tag in tags
    )

    combined_text = " ".join([
        dataset_id,
        description,
        tag_text,
        query,
    ])

    domain = detect_domain(
        combined_text
    )

    task = detect_task(
        combined_text
    )

    return {
        "id": f"hf_{dataset_id.replace('/', '_')}",

        "name": dataset_id,

        "domain": domain,

        "description": description,

        "task": task,

        "size": "Not specified",

        "format": "Not specified",

        "source": "Hugging Face Datasets",

        "license": "Check dataset card",

        "recommended_algorithms": [],

        "recommended_projects": [],

        "source_url":
            f"https://huggingface.co/datasets/{dataset_id}",

        "search_query": query,

        "tags": tags,
    }


# ------------------------------------------------------------
# Main collector
# ------------------------------------------------------------

def collect_datasets():

    print("=" * 70)
    print("AI INNOVATION MENTOR - AUTOMATED DATASET COLLECTOR")
    print("=" * 70)

    all_datasets = {}

    for query in SEARCH_QUERIES:

        print()
        print(
            f"[SEARCH] {query}"
        )

        results = search_huggingface(
            query=query,
            limit=20,
        )

        print(
            f"[FOUND] {len(results)} datasets"
        )

        for dataset in results:

            dataset_id = dataset.get("id")

            if not dataset_id:
                continue

            if dataset_id in all_datasets:
                continue

            converted = convert_dataset(
                dataset,
                query,
            )

            all_datasets[
                dataset_id
            ] = converted

    final_datasets = list(
        all_datasets.values()
    )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            final_datasets,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print()
    print("=" * 70)
    print("COLLECTION COMPLETED")
    print("=" * 70)

    print(
        f"Unique datasets collected: "
        f"{len(final_datasets)}"
    )

    print(
        f"Output file: "
        f"{OUTPUT_FILE}"
    )


if __name__ == "__main__":
    collect_datasets()