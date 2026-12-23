import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

IEEE_API_KEY = os.getenv("IEEE_API_KEY") or os.getenv("IEEE_XPLORE_API_KEY")

BASE_URL = "https://ieeexploreapi.ieee.org/api/v1/search/articles"

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "data" / "papers_candidates.json"

TARGET_YEAR = 2026

# Number of results requested from IEEE per query.
# IEEE API supports up to 200 records per request.
RESULTS_PER_QUERY = 100

# Delay between API requests.
REQUEST_DELAY_SECONDS = 1.0


# ============================================================
# TARGET DOMAINS
# ============================================================

DOMAIN_QUERIES = {
    "Agriculture": [
        '"artificial intelligence" AND agriculture',
        '"machine learning" AND agriculture',
        '"deep learning" AND agriculture',
        '"large language model" AND agriculture',
        '"generative AI" AND agriculture',
        '"computer vision" AND agriculture',
    ],

    "Cybersecurity": [
        '"artificial intelligence" AND cybersecurity',
        '"machine learning" AND cybersecurity',
        '"deep learning" AND cybersecurity',
        '"large language model" AND cybersecurity',
        '"generative AI" AND cybersecurity',
        '"retrieval augmented generation" AND cybersecurity',
    ],

    "Education": [
        '"artificial intelligence" AND education',
        '"machine learning" AND education',
        '"deep learning" AND education',
        '"large language model" AND education',
        '"generative AI" AND education',
        '"retrieval augmented generation" AND education',
    ],
}


# ============================================================
# VALIDATION
# ============================================================

def validate_configuration():
    """Check required configuration."""

    if not IEEE_API_KEY:
        print("=" * 70)
        print("ERROR: IEEE_API_KEY is not configured.")
        print()
        print("Add this to your .env file:")
        print("IEEE_API_KEY=your_api_key_here")
        print("=" * 70)
        raise SystemExit(1)


# ============================================================
# IEEE API
# ============================================================

def search_ieee(query: str):
    """
    Search IEEE Xplore Metadata API.

    We explicitly filter to publication year 2026.
    """

    params = {
        "apikey": IEEE_API_KEY,
        "querytext": query,
        "start_year": TARGET_YEAR,
        "end_year": TARGET_YEAR,
        "start_record": 1,
        "max_records": RESULTS_PER_QUERY,
        "format": "json",
    }

    try:
        response = requests.get(
            BASE_URL,
            params=params,
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

        return data

    except requests.exceptions.HTTPError as exc:
        print(f"  HTTP error: {exc}")

        if response is not None:
            print(f"  Response: {response.text[:500]}")

        return None

    except requests.exceptions.RequestException as exc:
        print(f"  Request error: {exc}")
        return None

    except ValueError as exc:
        print(f"  Invalid JSON response: {exc}")
        return None


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_paper(article: dict, domain: str, query: str):
    """
    Convert IEEE metadata into our internal candidate-paper format.
    """

    publication_year = article.get("publication_year")

    # Strict year check.
    if str(publication_year) != str(TARGET_YEAR):
        return None

    title = article.get("title", "").strip()

    if not title:
        return None

    authors = article.get("authors", [])

    author_names = []

    if isinstance(authors, list):
        for author in authors:

            if isinstance(author, dict):
                name = (
                    author.get("full_name")
                    or author.get("name")
                )

                if name:
                    author_names.append(name)

            elif isinstance(author, str):
                author_names.append(author)

    elif isinstance(authors, str):
        author_names.append(authors)

    abstract = article.get("abstract", "") or ""

    author_terms = article.get("author_terms", "")
    ieee_terms = article.get("ieee_terms", "")

    if isinstance(author_terms, list):
        author_terms = ", ".join(
            str(x) for x in author_terms
        )

    if isinstance(ieee_terms, list):
        ieee_terms = ", ".join(
            str(x) for x in ieee_terms
        )

    article_number = article.get("article_number")

    doi = article.get("doi", "")

    ieee_url = ""

    if article_number:
        ieee_url = (
            "https://ieeexplore.ieee.org/document/"
            + str(article_number)
        )

    return {
        "id": f"ieee_{article_number}" if article_number else "",
        "article_number": article_number,
        "title": title,
        "authors": author_names,
        "abstract": abstract,
        "publication_year": publication_year,
        "publication_date": article.get("publication_date"),
        "publication_title": article.get("publication_title"),
        "publisher": article.get("publisher"),
        "content_type": article.get("content_type"),
        "doi": doi,
        "author_terms": author_terms,
        "ieee_terms": ieee_terms,
        "source": "IEEE Xplore",
        "source_url": ieee_url,
        "candidate_domain": domain,
        "search_query": query,
        "ai_screened": False,
        "verified": False,
    }


# ============================================================
# DUPLICATE HANDLING
# ============================================================

def get_unique_key(paper: dict):
    """
    Prefer IEEE article number.
    Fall back to DOI/title.
    """

    article_number = paper.get("article_number")

    if article_number:
        return f"article:{article_number}"

    doi = paper.get("doi")

    if doi:
        return f"doi:{doi.lower().strip()}"

    title = paper.get("title", "").lower().strip()

    return f"title:{title}"


def deduplicate(papers):
    """Remove duplicate IEEE records."""

    unique = {}

    for paper in papers:

        key = get_unique_key(paper)

        if key not in unique:
            unique[key] = paper

    return list(unique.values())


# ============================================================
# MAIN COLLECTION
# ============================================================

def collect_papers():

    validate_configuration()

    print("=" * 70)
    print("AI INNOVATION MENTOR - AUTOMATED IEEE PAPER COLLECTION")
    print("=" * 70)

    print(f"Target publication year: {TARGET_YEAR}")
    print(f"Target domains: {len(DOMAIN_QUERIES)}")
    print()

    all_papers = []

    total_queries = sum(
        len(queries)
        for queries in DOMAIN_QUERIES.values()
    )

    current_query = 0

    for domain, queries in DOMAIN_QUERIES.items():

        print("-" * 70)
        print(f"DOMAIN: {domain}")
        print("-" * 70)

        for query in queries:

            current_query += 1

            print()
            print(
                f"[{current_query}/{total_queries}] "
                f"Searching IEEE..."
            )

            print(f"Query: {query}")

            data = search_ieee(query)

            if not data:
                print("  No response / request failed.")
                continue

            articles = data.get("articles", [])

            total_found = data.get(
                "totalfound",
                len(articles)
            )

            print(f"  IEEE records found: {total_found}")
            print(f"  Records returned: {len(articles)}")

            accepted = 0

            for article in articles:

                paper = normalize_paper(
                    article=article,
                    domain=domain,
                    query=query,
                )

                if paper:
                    all_papers.append(paper)
                    accepted += 1

            print(
                f"  Accepted 2026 papers: {accepted}"
            )

            time.sleep(REQUEST_DELAY_SECONDS)

    # --------------------------------------------------------
    # Deduplicate
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("DEDUPLICATING")
    print("=" * 70)

    before = len(all_papers)

    unique_papers = deduplicate(all_papers)

    after = len(unique_papers)

    print(f"Before deduplication: {before}")
    print(f"After deduplication:  {after}")
    print(f"Duplicates removed:   {before - after}")

    # --------------------------------------------------------
    # Domain statistics
    # --------------------------------------------------------

    domain_counts = {}

    for paper in unique_papers:

        domain = paper.get(
            "candidate_domain",
            "Unknown"
        )

        domain_counts[domain] = (
            domain_counts.get(domain, 0) + 1
        )

    print()
    print("DOMAIN COUNTS")

    for domain, count in sorted(
        domain_counts.items()
    ):
        print(f"  {domain}: {count}")

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output = {
        "collection_type": "IEEE_XPLORE_AUTOMATED",
        "target_publication_year": TARGET_YEAR,
        "total_candidates": len(unique_papers),
        "domains": domain_counts,
        "papers": unique_papers,
    }

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print()
    print("=" * 70)
    print("COLLECTION COMPLETED")
    print("=" * 70)

    print(f"Total candidate papers: {len(unique_papers)}")
    print(f"Output: {OUTPUT_FILE}")

    print()
    print("IMPORTANT:")
    print(
        "These are candidate papers. "
        "They have NOT yet passed AI relevance screening."
    )

    print(
        "Existing data/papers.json was NOT modified."
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    collect_papers()