import json
import time
from pathlib import Path

import requests


API_URL = "https://api.openalex.org/works"

SEARCH_TOPICS = [
    "machine learning",
    "deep learning",
    "natural language processing",
    "computer vision",
    "artificial intelligence",
    "generative artificial intelligence",
    "large language models",
    "retrieval augmented generation",
    "explainable artificial intelligence",
    "artificial intelligence healthcare",
]

# Number of papers to collect for each topic
PAPERS_PER_TOPIC = 50

# Number of papers requested in each API request
PAGE_SIZE = 50

# Maximum number of pages to retrieve for each topic
MAX_PAGES = 1

OUTPUT_FILE = Path("data/papers.json")
SUMMARY_FILE = Path("data/collection_summary.json")


def reconstruct_abstract(inverted_index):
    """Convert OpenAlex abstract inverted index into normal text."""
    if not inverted_index:
        return ""

    words = []

    for word, positions in inverted_index.items():
        for position in positions:
            words.append((position, word))

    words.sort(key=lambda item: item[0])

    return " ".join(word for _, word in words)


def get_authors(authorships):
    """Extract author display names."""
    authors = []

    for authorship in authorships or []:
        author = authorship.get("author") or {}
        name = author.get("display_name")

        if name:
            authors.append(name)

    return authors


def get_concepts(concepts):
    """Extract OpenAlex concept names."""
    result = []

    for concept in concepts or []:
        name = concept.get("display_name")

        if name:
            result.append(name)

    return result


def get_topics(topics):
    """Extract OpenAlex topic names."""
    result = []

    for topic in topics or []:
        name = topic.get("display_name")

        if name:
            result.append(name)

    return result


def get_keywords(keywords):
    """Extract OpenAlex keyword names."""
    result = []

    for keyword in keywords or []:
        name = keyword.get("display_name")

        if name:
            result.append(name)

    return result


def collect_papers_per_topic(
    topic,
    per_page=PAPERS_PER_TOPIC,
):
    """Collect papers for one topic from OpenAlex."""

    params = {
        "search": topic,
        "per-page": min(per_page, 200),
        "page": 1,
        "select": (
            "id,doi,title,publication_year,publication_date,"
            "authorships,abstract_inverted_index,primary_location,"
            "open_access,cited_by_count,type,concepts,topics,keywords"
        ),
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=60,
    )

    response.raise_for_status()

    data = response.json()
    papers = []

    for work in data.get("results", []):
        title = (work.get("title") or "").strip()

        # Ignore records without a meaningful title
        if not title:
            continue

        primary_location = work.get("primary_location") or {}
        source = primary_location.get("source") or {}

        abstract = reconstruct_abstract(
            work.get("abstract_inverted_index")
        )

        paper = {
            "id": work.get("id"),
            "title": title,
            "authors": get_authors(
                work.get("authorships")
            ),
            "abstract": abstract,
            "publication_year": work.get(
                "publication_year"
            ),
            "publication_date": work.get(
                "publication_date"
            ),
            "doi": work.get("doi"),
            "venue": source.get(
                "display_name"
            ) or "",
            "paper_url": (
                primary_location.get(
                    "landing_page_url"
                )
                or work.get("id")
                or ""
            ),
            "open_access": (
                work.get("open_access") or {}
            ).get("is_oa", False),
            "citation_count": work.get(
                "cited_by_count",
                0,
            ),
            "type": work.get("type") or "",
            "source_topic": topic,
            "concepts": get_concepts(
                work.get("concepts")
            ),
            "openalex_topics": get_topics(
                work.get("topics")
            ),
            "keywords": get_keywords(
                work.get("keywords")
            ),
        }

        papers.append(paper)

    return papers


def normalize_doi(doi):
    """Normalize DOI for duplicate detection."""
    return (
        (doi or "")
        .strip()
        .lower()
        .replace("https://doi.org/", "")
        .replace("http://doi.org/", "")
        .replace("doi:", "")
        .strip()
    )


def normalize_title(title):
    """Normalize title for duplicate detection."""
    return " ".join(
        (title or "")
        .lower()
        .replace(":", " ")
        .replace(",", " ")
        .replace(".", " ")
        .split()
    )


def deduplicate_papers(papers):
    """Remove duplicate papers using DOI or title."""
    unique_papers = {}
    duplicate_count = 0

    for paper in papers:
        doi = normalize_doi(
            paper.get("doi")
        )

        title = normalize_title(
            paper.get("title")
        )

        if doi:
            key = f"doi:{doi}"
        else:
            key = f"title:{title}"

        if key in unique_papers:
            duplicate_count += 1

            # Prefer the record with a longer abstract
            existing = unique_papers[key]

            if len(
                paper.get("abstract", "")
            ) > len(
                existing.get("abstract", "")
            ):
                unique_papers[key] = paper
        else:
            unique_papers[key] = paper

    return list(unique_papers.values()), duplicate_count


def sort_papers(papers):
    """Sort papers by publication year and title."""
    return sorted(
        papers,
        key=lambda paper: (
            -(paper.get("publication_year") or 0),
            paper.get("title", "").lower(),
        ),
    )


def main():
    all_papers = []
    topic_summary = {}

    print("Starting OpenAlex knowledge base expansion...\n")

    for topic in SEARCH_TOPICS:
        print(f"Collecting papers for: {topic}")

        try:
            papers = collect_papers_per_topic(
                topic,
                per_page=PAPERS_PER_TOPIC,
            )

            all_papers.extend(papers)

            topic_summary[topic] = {
                "requested": PAPERS_PER_TOPIC,
                "retrieved": len(papers),
            }

            print(
                f"  Retrieved: {len(papers)} papers"
            )

        except requests.RequestException as error:
            topic_summary[topic] = {
                "requested": PAPERS_PER_TOPIC,
                "retrieved": 0,
                "error": str(error),
            }

            print(
                f"  Error while collecting "
                f"'{topic}': {error}"
            )

        # Avoid sending requests too quickly
        time.sleep(1)

    final_papers, duplicate_count = (
        deduplicate_papers(all_papers)
    )

    final_papers = sort_papers(final_papers)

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
            final_papers,
            file,
            indent=2,
            ensure_ascii=False,
        )

    summary = {
        "source": "OpenAlex",
        "topics": SEARCH_TOPICS,
        "papers_requested_per_topic": PAPERS_PER_TOPIC,
        "total_raw_records": len(all_papers),
        "duplicate_records_removed": duplicate_count,
        "total_unique_papers": len(final_papers),
        "topics_summary": topic_summary,
        "output_file": str(OUTPUT_FILE),
    }

    with open(
        SUMMARY_FILE,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            summary,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print("\nCollection completed.")
    print(
        f"Total raw records: {len(all_papers)}"
    )
    print(
        f"Duplicates removed: {duplicate_count}"
    )
    print(
        f"Total unique papers: {len(final_papers)}"
    )
    print(
        f"Saved papers to: {OUTPUT_FILE}"
    )
    print(
        f"Saved summary to: {SUMMARY_FILE}"
    )


if __name__ == "__main__":
    main()