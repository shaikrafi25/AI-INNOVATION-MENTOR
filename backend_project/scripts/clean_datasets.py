import json
import re
from pathlib import Path


# ============================================================
# AI INNOVATION MENTOR
# Dataset Knowledge Base Cleaner
# ============================================================

INPUT_FILE = Path("data/datasets_collected.json")
OUTPUT_FILE = Path("data/datasets_cleaned.json")


# ------------------------------------------------------------
# Domain keywords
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
        "heart disease",
        "cardiology",
        "radiology",
        "xray",
        "mri",
        "ct scan",
        "pathology",
        "ultrasound",
        "brain tumor",
        "intracranial",
    ],

    "Computer Vision": [
        "computer vision",
        "image classification",
        "object detection",
        "image segmentation",
        "face recognition",
        "facial recognition",
        "traffic sign",
        "image dataset",
        "images",
        "video dataset",
        "visual",
        "ocr",
    ],

    "Cybersecurity": [
        "cybersecurity",
        "cyber security",
        "intrusion detection",
        "network intrusion",
        "network security",
        "malware",
        "phishing",
        "botnet",
        "ddos",
        "cyber attack",
        "security logs",
        "threat detection",
        "ids dataset",
    ],

    "Natural Language Processing": [
        "natural language processing",
        "nlp",
        "text classification",
        "sentiment analysis",
        "question answering",
        "text dataset",
        "language model",
        "named entity",
        "spam detection",
        "news classification",
        "document classification",
        "text generation",
        "summarization",
        "translation",
    ],

    "Education": [
        "education",
        "student performance",
        "student data",
        "learning analytics",
        "academic",
        "school",
        "university",
        "learner",
        "course",
        "educational",
    ],

    "Agriculture": [
        "agriculture",
        "agricultural",
        "crop",
        "plant disease",
        "plant leaf",
        "farming",
        "soil",
        "pest",
        "rice disease",
        "wheat disease",
    ],

    "Generative AI": [
        "large language model",
        "llm",
        "generative ai",
        "generative",
        "retrieval augmented generation",
        "rag",
        "instruction tuning",
        "chatbot",
        "llm dataset",
    ],
}


# ------------------------------------------------------------
# Task keywords
# ------------------------------------------------------------

TASK_KEYWORDS = {
    "Image Classification": [
        "image classification",
        "image-classification",
    ],

    "Object Detection": [
        "object detection",
        "object-detection",
        "bounding box",
    ],

    "Image Segmentation": [
        "image segmentation",
        "semantic segmentation",
        "instance segmentation",
    ],

    "Text Classification": [
        "text classification",
        "text-classification",
        "topic classification",
        "document classification",
    ],

    "Sentiment Analysis": [
        "sentiment analysis",
        "sentiment",
    ],

    "Question Answering": [
        "question answering",
        "question-answering",
        "qa dataset",
    ],

    "Regression": [
        "regression dataset",
        "regression",
    ],

    "Classification": [
        "classification dataset",
        "multi-class classification",
        "multiclass classification",
        "binary classification",
    ],

    "Network Intrusion Detection": [
        "intrusion detection",
        "network intrusion",
        "intrusion detection system",
    ],

    "Medical Diagnosis": [
        "medical diagnosis",
        "disease diagnosis",
        "clinical diagnosis",
    ],

    "Speech Recognition": [
        "speech recognition",
        "automatic speech recognition",
        "voice recognition",
    ],

    "Text Generation": [
        "text generation",
        "language generation",
        "instruction tuning",
    ],
}


# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

def clean_text(value):
    if value is None:
        return ""

    return str(value).strip()


def normalize_text(value):
    value = clean_text(value)
    value = value.lower()
    value = re.sub(r"\s+", " ", value)
    return value


def get_tags(dataset):
    tags = dataset.get("tags", [])

    if not isinstance(tags, list):
        return []

    return [
        normalize_text(tag)
        for tag in tags
        if clean_text(tag)
    ]


# ------------------------------------------------------------
# Domain detection
# ------------------------------------------------------------

def detect_domain(dataset):

    name = normalize_text(dataset.get("name"))
    description = normalize_text(
        dataset.get("description")
    )
    query = normalize_text(
        dataset.get("search_query")
    )
    tags = get_tags(dataset)

    # Give the actual dataset metadata more importance
    # than the original search query.

    text = " ".join([
        name,
        description,
        " ".join(tags),
    ])

    scores = {}

    for domain, keywords in DOMAIN_KEYWORDS.items():

        score = 0

        for keyword in keywords:
            keyword = normalize_text(keyword)

            if keyword in text:
                score += 1

        scores[domain] = score

    best_domain = max(
        scores,
        key=scores.get
    )

    best_score = scores[best_domain]

    if best_score == 0:

        # Use original search query only as fallback.
        for domain, keywords in DOMAIN_KEYWORDS.items():

            for keyword in keywords:

                if normalize_text(keyword) in query:
                    return domain

        return "General Machine Learning"

    return best_domain


# ------------------------------------------------------------
# Task detection
# ------------------------------------------------------------

def detect_task(dataset):

    name = normalize_text(
        dataset.get("name")
    )

    description = normalize_text(
        dataset.get("description")
    )

    tags = get_tags(dataset)

    text = " ".join([
        name,
        description,
        " ".join(tags),
    ])

    # Strong task signals from Hugging Face tags
    # are preferred over weak name matching.

    if (
        "task_categories:text-classification" in tags
        or "task_ids:text-classification" in tags
        or "task_ids:topic-classification" in tags
    ):
        return "Text Classification"

    if (
        "task_categories:image-classification" in tags
        or "task_ids:image-classification" in tags
    ):
        return "Image Classification"

    if (
        "task_categories:object-detection" in tags
        or "task_ids:object-detection" in tags
    ):
        return "Object Detection"

    if (
        "task_categories:question-answering" in tags
        or "task_ids:question-answering" in tags
        or "task_ids:open-domain-qa" in tags
    ):
        return "Question Answering"

    if (
        "task_categories:text-generation" in tags
        or "task_ids:language-modeling" in tags
    ):
        return "Text Generation"

    # Keyword-based fallback

    for task, keywords in TASK_KEYWORDS.items():

        for keyword in keywords:

            if normalize_text(keyword) in text:
                return task

    return "General Machine Learning"


# ------------------------------------------------------------
# Detect modality / format
# ------------------------------------------------------------

def detect_format(dataset):

    tags = get_tags(dataset)

    for tag in tags:

        if tag.startswith("format:"):
            return tag.replace(
                "format:",
                ""
            )

    for tag in tags:

        if tag.startswith("modality:"):

            modality = tag.replace(
                "modality:",
                ""
            )

            if modality == "image":
                return "Images"

            if modality == "text":
                return "Text"

            if modality == "tabular":
                return "Tabular"

            if modality == "audio":
                return "Audio"

            if modality == "video":
                return "Video"

    return dataset.get(
        "format",
        "Not specified"
    )


# ------------------------------------------------------------
# Detect size
# ------------------------------------------------------------

def detect_size(dataset):

    tags = get_tags(dataset)

    for tag in tags:

        if tag.startswith("size_categories:"):

            return tag.replace(
                "size_categories:",
                ""
            )

    return dataset.get(
        "size",
        "Not specified"
    )


# ------------------------------------------------------------
# Quality filtering
# ------------------------------------------------------------

def is_valid_dataset(dataset):

    name = clean_text(
        dataset.get("name")
    )

    description = clean_text(
        dataset.get("description")
    )

    source_url = clean_text(
        dataset.get("source_url")
    )

    if not name:
        return False

    if not source_url:
        return False

    # Remove datasets with no useful description.
    if len(description) < 20:
        return False

    # Remove obvious temporary/demo datasets.
    bad_patterns = [
        "autotrain-data",
        "dummy",
        "test-dataset",
        "test_dataset",
        "example-dataset",
        "example_dataset",
    ]

    combined = normalize_text(
        name + " " + description
    )

    for pattern in bad_patterns:

        if pattern in combined:
            return False

    return True


# ------------------------------------------------------------
# Clean one dataset
# ------------------------------------------------------------

def clean_dataset(dataset):

    name = clean_text(
        dataset.get("name")
    )

    description = clean_text(
        dataset.get("description")
    )

    domain = detect_domain(dataset)

    task = detect_task(dataset)

    dataset_format = detect_format(
        dataset
    )

    size = detect_size(
        dataset
    )

    tags = dataset.get("tags", [])

    if not isinstance(tags, list):
        tags = []

    return {
        "id": dataset.get("id"),

        "name": name,

        "domain": domain,

        "description": description,

        "task": task,

        "size": size,

        "format": dataset_format,

        "source": dataset.get(
            "source",
            "Hugging Face Datasets"
        ),

        "license": dataset.get(
            "license",
            "Check dataset card"
        ),

        "recommended_algorithms":
            dataset.get(
                "recommended_algorithms",
                []
            ),

        "recommended_projects":
            dataset.get(
                "recommended_projects",
                []
            ),

        "source_url":
            dataset.get(
                "source_url"
            ),

        "tags": tags,
    }


# ------------------------------------------------------------
# Main cleaner
# ------------------------------------------------------------

def clean_datasets():

    print("=" * 70)
    print("AI INNOVATION MENTOR - DATASET CLEANER")
    print("=" * 70)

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
        f"[INPUT] Datasets loaded: "
        f"{len(datasets)}"
    )

    valid_datasets = []

    seen_names = set()

    removed_invalid = 0
    removed_duplicates = 0

    for dataset in datasets:

        if not is_valid_dataset(dataset):

            removed_invalid += 1
            continue

        cleaned = clean_dataset(
            dataset
        )

        normalized_name = normalize_text(
            cleaned["name"]
        )

        if normalized_name in seen_names:

            removed_duplicates += 1
            continue

        seen_names.add(
            normalized_name
        )

        valid_datasets.append(
            cleaned
        )

    # --------------------------------------------------------
    # Domain statistics
    # --------------------------------------------------------

    domain_counts = {}

    for dataset in valid_datasets:

        domain = dataset["domain"]

        domain_counts[domain] = (
            domain_counts.get(domain, 0) + 1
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
            valid_datasets,
            file,
            indent=2,
            ensure_ascii=False
        )

    print()
    print("=" * 70)
    print("CLEANING COMPLETED")
    print("=" * 70)

    print(
        f"Input datasets       : {len(datasets)}"
    )

    print(
        f"Invalid removed      : {removed_invalid}"
    )

    print(
        f"Duplicates removed   : {removed_duplicates}"
    )

    print(
        f"Final datasets       : {len(valid_datasets)}"
    )

    print()
    print("DOMAIN DISTRIBUTION")
    print("-" * 40)

    for domain, count in sorted(
        domain_counts.items(),
        key=lambda item: item[1],
        reverse=True
    ):

        print(
            f"{domain:<30} {count}"
        )

    print()
    print(
        f"Output file: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    clean_datasets()