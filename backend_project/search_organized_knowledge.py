import json
from pathlib import Path


# Location of organized knowledge files
BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = BASE_DIR / "data" / "organized_knowledge"


# Available categories
CATEGORY_FILES = {
    "papers": "papers.json",
    "projects": "projects.json",
    "datasets": "datasets.json",
    "algorithms": "algorithms.json",
    "all": "all_records.json",
}


def load_records(category):
    """Load records from the selected category."""
    if category not in CATEGORY_FILES:
        print(f"Invalid category: {category}")
        return []

    file_path = KNOWLEDGE_DIR / CATEGORY_FILES[category]

    if not file_path.exists():
        print(f"File not found: {file_path}")
        return []

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def search_records(records, query, top_k=5):
    """Search records using keyword matching."""
    query_words = query.lower().split()
    results = []

    for record in records:
        # Convert the complete record into searchable text
        searchable_text = json.dumps(
            record, ensure_ascii=False
        ).lower()

        # Count how many query words appear in the record
        score = sum(
            1 for word in query_words
            if word in searchable_text
        )

        if score > 0:
            results.append((score, record))

    # Sort by highest matching score
    results.sort(key=lambda item: item[0], reverse=True)

    return results[:top_k]


def display_results(results):
    """Display search results."""
    if not results:
        print("\nNo matching records found.")
        return

    print(f"\nFound {len(results)} relevant records:\n")

    for index, (score, record) in enumerate(results, start=1):
        print("=" * 70)
        print(f"Result {index} | Match score: {score}")

        if isinstance(record, dict):
            # Display important fields first
            title = (
                record.get("title")
                or record.get("paper_title")
                or record.get("name")
                or "No title available"
            )

            print(f"Title: {title}")

            if record.get("authors"):
                print(f"Authors: {record['authors']}")

            if record.get("abstract"):
                print(f"Abstract: {record['abstract'][:300]}...")

            if record.get("url"):
                print(f"URL: {record['url']}")

            if record.get("category"):
                print(f"Category: {record['category']}")
        else:
            print(record)

    print("=" * 70)


def main():
    print("=" * 70)
    print("ORGANIZED KNOWLEDGE SEARCH")
    print("=" * 70)

    print("\nAvailable categories:")
    print("1. papers")
    print("2. projects")
    print("3. datasets")
    print("4. algorithms")
    print("5. all")

    category = input("\nEnter category: ").strip().lower()
    query = input("Enter search query: ").strip()

    if not query:
        print("Search query cannot be empty.")
        return

    records = load_records(category)

    if not records:
        print("No records available for this category.")
        return

    print(f"\nLoaded {len(records)} records from '{category}'.")

    results = search_records(records, query, top_k=5)
    display_results(results)


if __name__ == "__main__":
    main()