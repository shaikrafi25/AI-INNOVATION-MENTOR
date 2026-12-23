import json
from pathlib import Path


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

INPUT_FILES = [
    DATA_DIR / "papers_2026_llm_rag_verified.json",
    DATA_DIR / "papers_2026_computer_vision_verified.json",
    DATA_DIR / "papers_2026_healthcare_medical_ai_verified.json",
]

OUTPUT_FILE = DATA_DIR / "papers.json"


# ============================================================
# DOMAIN NORMALIZATION
# ============================================================

def normalize_domain(domain):
    """
    Convert source-domain names into the project's
    standard domain names.
    """

    if not domain:
        return None

    domain = domain.strip()

    # Agentic AI is treated as a subcategory
    # of the LLM/RAG domain for this test dataset.
    if domain == "Agentic_AI":
        return "LLM_RAG"

    return domain


# ============================================================
# PAPER NORMALIZATION
# ============================================================

def normalize_paper(paper):
    """
    Convert different paper JSON structures into
    one common structure.
    """

    source_domain = paper.get("domain")

    source_domain = normalize_domain(
        source_domain
    )

    normalized = {
        "id": paper.get("id"),

        "title": paper.get("title"),

        "authors": paper.get(
            "authors",
            []
        ),

        "year": paper.get("year"),

        "venue": paper.get("venue"),

        "publication_date": paper.get(
            "publication_date"
        ),

        "conference_dates": paper.get(
            "conference_dates"
        ),

        "doi": paper.get("doi"),

        "pages": paper.get("pages"),

        # IMPORTANT:
        # A paper can belong to multiple domains.
        "domains": (
            [source_domain]
            if source_domain
            else []
        ),

        "subcategory": paper.get(
            "subcategory"
        ),

        "type": paper.get("type"),

        "problem": paper.get(
            "problem"
        ),

        "methodology": paper.get(
            "methodology"
        ),

        # Different source files may use
        # different field names.
        "models": (
            paper.get("models")
            or paper.get("models_or_methods")
            or paper.get("models_or_methods_used")
            or []
        ),

        "technologies": paper.get(
            "technologies",
            []
        ),

        "dataset": paper.get(
            "dataset"
        ),

        "knowledge_base": paper.get(
            "knowledge_base"
        ),

        "evaluation": paper.get(
            "evaluation"
        ),

        "results": paper.get(
            "results"
        ),

        "limitations": paper.get(
            "limitations",
            []
        ),

        "relevance_to_ai_innovation_mentor":
            paper.get(
                "relevance_to_ai_innovation_mentor"
            ),

        "keywords": paper.get(
            "keywords",
            []
        ),

        "source_verification": paper.get(
            "source_verification",
            {}
        ),
    }

    # ========================================================
    # ENSURE LIST TYPES
    # ========================================================

    if isinstance(
        normalized["authors"],
        str
    ):
        normalized["authors"] = [
            normalized["authors"]
        ]

    if isinstance(
        normalized["models"],
        str
    ):
        normalized["models"] = [
            normalized["models"]
        ]

    if isinstance(
        normalized["technologies"],
        str
    ):
        normalized["technologies"] = [
            normalized["technologies"]
        ]

    if isinstance(
        normalized["limitations"],
        str
    ):
        normalized["limitations"] = [
            normalized["limitations"]
        ]

    if isinstance(
        normalized["keywords"],
        str
    ):
        normalized["keywords"] = [
            normalized["keywords"]
        ]

    return normalized


# ============================================================
# MERGE DUPLICATE PAPERS
# ============================================================

def merge_papers(existing, new):
    """
    Merge two records representing the same paper.

    The first record remains the canonical record.

    Domains, authors, models, technologies,
    limitations and keywords are combined.
    """

    # --------------------------------------------------------
    # Merge domains
    # --------------------------------------------------------

    existing_domains = existing.get(
        "domains",
        []
    )

    new_domains = new.get(
        "domains",
        []
    )

    for domain in new_domains:

        if (
            domain
            and domain not in existing_domains
        ):
            existing_domains.append(domain)

    existing["domains"] = existing_domains

    # --------------------------------------------------------
    # Merge list fields
    # --------------------------------------------------------

    list_fields = [
        "authors",
        "models",
        "technologies",
        "limitations",
        "keywords",
    ]

    for field in list_fields:

        existing_values = (
            existing.get(field)
            or []
        )

        new_values = (
            new.get(field)
            or []
        )

        if not isinstance(
            existing_values,
            list
        ):
            existing_values = [
                existing_values
            ]

        if not isinstance(
            new_values,
            list
        ):
            new_values = [
                new_values
            ]

        for value in new_values:

            if (
                value
                and value not in existing_values
            ):
                existing_values.append(value)

        existing[field] = existing_values

    # --------------------------------------------------------
    # Fill missing fields
    # --------------------------------------------------------

    for key, value in new.items():

        # Domains already handled above.
        if key == "domains":
            continue

        current_value = existing.get(
            key
        )

        if (
            current_value is None
            or current_value == ""
            or current_value == []
            or current_value == {}
        ):

            if value not in (
                None,
                "",
                [],
                {}
            ):
                existing[key] = value

    return existing


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():

    all_papers = []

    print()
    print("=" * 38)
    print("   AI INNOVATION MENTOR")
    print("   PAPER NORMALIZATION")
    print("=" * 38)
    print()

    # ========================================================
    # READ SOURCE FILES
    # ========================================================

    for file_path in INPUT_FILES:

        print(
            f"Reading: {file_path.name}"
        )

        if not file_path.exists():

            print(
                f"ERROR: File not found: "
                f"{file_path}"
            )

            continue

        try:

            with open(
                file_path,
                "r",
                encoding="utf-8"
            ) as f:

                papers = json.load(f)

        except Exception as e:

            print(
                f"ERROR reading "
                f"{file_path.name}: {e}"
            )

            continue

        print(
            f"  Papers found: "
            f"{len(papers)}"
        )

        for paper in papers:

            normalized = normalize_paper(
                paper
            )

            all_papers.append(
                normalized
            )

    # ========================================================
    # MERGE DUPLICATES BY TITLE
    # ========================================================

    unique_papers = {}

    duplicate_count = 0

    for paper in all_papers:

        title = (
            paper.get("title")
            or ""
        ).strip().lower()

        if not title:

            print(
                "WARNING: Paper without "
                f"title: {paper.get('id')}"
            )

            continue

        # ----------------------------------------------------
        # Existing paper found
        # ----------------------------------------------------

        if title in unique_papers:

            duplicate_count += 1

            print()
            print(
                "Merged duplicate paper:"
            )

            print(
                f"  Title: "
                f"{paper.get('title')}"
            )

            print(
                f"  ID: "
                f"{paper.get('id')}"
            )

            unique_papers[title] = (
                merge_papers(
                    unique_papers[title],
                    paper
                )
            )

        # ----------------------------------------------------
        # New paper
        # ----------------------------------------------------

        else:

            unique_papers[title] = paper

    all_papers = list(
        unique_papers.values()
    )

    # ========================================================
    # SORT PAPERS
    # ========================================================

    all_papers.sort(
        key=lambda x: (
            x.get("title") or ""
        )
    )

    # ========================================================
    # SAVE PAPERS.JSON
    # ========================================================

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            all_papers,
            f,
            indent=2,
            ensure_ascii=False
        )

    # ========================================================
    # DOMAIN COVERAGE
    # ========================================================

    domain_counts = {}

    for paper in all_papers:

        domains = paper.get(
            "domains",
            []
        )

        for domain in domains:

            domain_counts[domain] = (
                domain_counts.get(
                    domain,
                    0
                ) + 1
            )

    # ========================================================
    # SUMMARY
    # ========================================================

    print()
    print("=" * 38)
    print("NORMALIZATION COMPLETED")
    print("=" * 38)

    source_count = (
        len(all_papers)
        + duplicate_count
    )

    print()
    print(
        f"Source records       : "
        f"{source_count}"
    )

    print(
        f"Unique papers        : "
        f"{len(all_papers)}"
    )

    print(
        f"Merged duplicates    : "
        f"{duplicate_count}"
    )

    print()
    print("Domain coverage:")

    for domain, count in sorted(
        domain_counts.items()
    ):

        print(
            f"  {domain}: "
            f"{count} papers"
        )

    # ========================================================
    # DOMAIN ASSIGNMENT TOTAL
    # ========================================================

    total_domain_assignments = sum(
        domain_counts.values()
    )

    print()
    print(
        f"Total domain assignments: "
        f"{total_domain_assignments}"
    )

    print()
    print("Output file:")

    print(
        f"  {OUTPUT_FILE}"
    )

    print()
    print("=" * 38)
    print()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()