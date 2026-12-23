import chromadb
import json
import re
from pathlib import Path

# ============================================================
# 1. Connect to ChromaDB
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
CHROMA_PATH = BASE_DIR / "chroma_db"

client = chromadb.PersistentClient(path=str(CHROMA_PATH))

collection = client.get_collection("research_papers")

data = collection.get(
    include=["metadatas", "documents"]
)

metadatas = data.get("metadatas", [])
documents = data.get("documents", [])
ids = data.get("ids", [])

print("=" * 70)
print("KNOWLEDGE BASE ORGANIZATION")
print("=" * 70)

print("Total records in ChromaDB:", len(ids))

# ============================================================
# 2. Classification function
# ============================================================

def classify_record(metadata, document, record_id=""):
    metadata = metadata or {}
    document = document or ""

    # Use existing type/category if available
    existing_type = (
        metadata.get("type")
        or metadata.get("category")
        or ""
    ).lower().strip()

    if existing_type in ["paper", "papers", "research_paper", "research paper"]:
        return "paper"

    if existing_type in ["project", "projects"]:
        return "project"

    if existing_type in ["dataset", "datasets"]:
        return "dataset"

    if existing_type in ["algorithm", "algorithms", "model"]:
        return "algorithm"

    # Explicit ID/URL provenance checks prevent OpenAlex & seed papers from
    # being misclassified by keyword matching inside paper titles/abstracts.
    id_str = str(record_id or metadata.get("id") or "").lower()
    url_str = str(metadata.get("url") or "").lower()
    if (
        "openalex.org" in id_str
        or "openalex.org" in url_str
        or id_str.startswith("paper_")
        or metadata.get("paper_id")
    ):
        return "paper"
    if id_str.startswith("dataset_") or metadata.get("dataset_id"):
        return "dataset"
    if id_str.startswith("algo_") or metadata.get("algorithm_id"):
        return "algorithm"
    if id_str.startswith("project_") or metadata.get("project_id"):
        return "project"

    # Keyword-based classification for unknown records
    title = str(metadata.get("title", ""))
    domain = str(metadata.get("domain", ""))

    text = f"{title} {domain} {document}".lower()

    dataset_keywords = [
        "dataset",
        "data set",
        "data repository",
        "repository",
        "uci machine learning",
        "kaggle",
        "benchmark dataset",
        "data collection"
    ]

    project_keywords = [
        "project",
        "proposed system",
        "proposed framework",
        "application development",
        "system development",
        "web application",
        "mobile application",
        "implementation of"
    ]

    algorithm_keywords = [
        "algorithm",
        "random forest",
        "support vector machine",
        "svm",
        "neural network",
        "transformer",
        "bert",
        "resnet",
        "genetic algorithm",
        "decision tree",
        "k-means",
        "k means",
        "clustering algorithm",
        "reinforcement learning",
        "convolutional neural network",
        "cnn",
        "recurrent neural network",
        "rnn",
        "lstm"
    ]

    if any(keyword in text for keyword in dataset_keywords):
        return "dataset"

    elif any(keyword in text for keyword in project_keywords):
        return "project"

    elif any(keyword in text for keyword in algorithm_keywords):
        return "algorithm"

    else:
        return "paper"


# ============================================================
# 3. Helper functions
# ============================================================

def get_title(metadata, document):
    title = metadata.get("title")

    if title:
        return title

    match = re.search(
        r"Title:\s*(.*?)(?:\n|$)",
        document,
        re.IGNORECASE
    )

    return match.group(1).strip() if match else "Untitled"


def get_year(metadata, document):
    year = metadata.get("year")

    if year:
        return year

    match = re.search(
        r"Year:\s*(.*?)(?:\n|$)",
        document,
        re.IGNORECASE
    )

    return match.group(1).strip() if match else ""


def get_domain(metadata, document):
    domain = metadata.get("domain")

    if domain:
        return domain

    match = re.search(
        r"Domain:\s*(.*?)(?:\n|$)",
        document,
        re.IGNORECASE
    )

    return match.group(1).strip() if match else ""


def get_abstract(document):
    match = re.search(
        r"Abstract:\s*(.*)",
        document,
        re.IGNORECASE | re.DOTALL
    )

    return match.group(1).strip() if match else ""


# ============================================================
# 4. Create organized category containers
# ============================================================

organized = {
    "papers": [],
    "projects": [],
    "datasets": [],
    "algorithms": []
}

# ============================================================
# 5. Classify and organize every record
# ============================================================

for record_id, metadata, document in zip(
    ids,
    metadatas,
    documents
):
    metadata = metadata or {}
    document = document or ""

    record_type = classify_record(metadata, document, record_id=record_id)

    title = get_title(metadata, document)
    year = get_year(metadata, document)
    domain = get_domain(metadata, document)
    abstract = get_abstract(document)

    # Preserve all original information
    organized_record = {
        "id": record_id,
        "type": record_type,
        "title": title,
        "year": year,
        "domain": domain,
        "url": metadata.get("url", ""),
        "authors": metadata.get("authors", ""),
        "abstract": abstract,
        "original_metadata": metadata,
        "original_document": document
    }

    if record_type == "paper":
        organized["papers"].append(organized_record)

    elif record_type == "project":
        organized["projects"].append(organized_record)

    elif record_type == "dataset":
        organized["datasets"].append(organized_record)

    elif record_type == "algorithm":
        organized["algorithms"].append(organized_record)

# ============================================================
# 6. Save organized records
# ============================================================

output_folder = BASE_DIR / "data" / "organized_knowledge"
output_folder.mkdir(parents=True, exist_ok=True)

file_mapping = {
    "papers": "papers.json",
    "projects": "projects.json",
    "datasets": "datasets.json",
    "algorithms": "algorithms.json"
}

for category, filename in file_mapping.items():
    output_path = output_folder / filename

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            organized[category],
            file,
            indent=2,
            ensure_ascii=False
        )

    print(
        f"{category.capitalize():12}: "
        f"{len(organized[category])} records saved"
    )

# ============================================================
# 7. Save all organized records together
# ============================================================

all_records = []

for category_records in organized.values():
    all_records.extend(category_records)

with open(
    output_folder / "all_records.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        all_records,
        file,
        indent=2,
        ensure_ascii=False
    )

# ============================================================
# 8. Save summary
# ============================================================

summary = {
    "total_records": len(all_records),
    "categories": {
        "papers": len(organized["papers"]),
        "projects": len(organized["projects"]),
        "datasets": len(organized["datasets"]),
        "algorithms": len(organized["algorithms"])
    },
    "classification_method": (
        "Existing metadata type/category where available; "
        "keyword-based classification for unknown records"
    )
}

with open(
    output_folder / "organization_summary.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        summary,
        file,
        indent=2,
        ensure_ascii=False
    )

# ============================================================
# 9. Display final summary
# ============================================================

print("\n" + "=" * 70)
print("ORGANIZATION COMPLETE")
print("=" * 70)

print("Total organized records:", len(all_records))
print("Papers:", len(organized["papers"]))
print("Projects:", len(organized["projects"]))
print("Datasets:", len(organized["datasets"]))
print("Algorithms:", len(organized["algorithms"]))

print("\nFiles saved in:")
print("data/organized_knowledge/")