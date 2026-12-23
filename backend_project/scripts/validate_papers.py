import json
from pathlib import Path
from collections import Counter


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
PAPERS_FILE = BASE_DIR / "data" / "papers.json"


# ============================================================
# VALIDATION SETTINGS
# ============================================================

REQUIRED_FIELDS = [
    "id",
    "title",
    "year",
    "domains",
    "problem",
    "methodology",
    "dataset",
    "results",
]


VALID_DOMAINS = {
    "LLM_RAG",
    "Computer_Vision",
    "Healthcare_Medical_AI",
}


EXPECTED_UNIQUE_PAPERS = 22

EXPECTED_DOMAIN_COUNTS = {
    "LLM_RAG": 8,
    "Computer_Vision": 8,
    "Healthcare_Medical_AI": 8,
}


# ============================================================
# MAIN
# ============================================================

def main():

    print("\n======================================")
    print("   AI INNOVATION MENTOR")
    print("   PAPER VALIDATION")
    print("======================================\n")

    # --------------------------------------------------------
    # Check file
    # --------------------------------------------------------

    if not PAPERS_FILE.exists():

        print("ERROR: papers.json not found!")
        return

    # --------------------------------------------------------
    # Read JSON
    # --------------------------------------------------------

    try:

        with open(
            PAPERS_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            papers = json.load(f)

    except Exception as e:

        print(
            f"ERROR: Could not read papers.json: {e}"
        )

        return

    print(
        f"Total unique papers found: "
        f"{len(papers)}\n"
    )

    errors = []

    # ========================================================
    # CHECK TOTAL NUMBER OF UNIQUE PAPERS
    # ========================================================

    if len(papers) != EXPECTED_UNIQUE_PAPERS:

        errors.append(
            f"Expected {EXPECTED_UNIQUE_PAPERS} "
            f"unique papers but found {len(papers)}"
        )

    # ========================================================
    # CHECK DUPLICATE IDs
    # ========================================================

    ids = [
        paper.get("id")
        for paper in papers
    ]

    duplicate_ids = [
        paper_id
        for paper_id, count in Counter(ids).items()
        if count > 1
    ]

    if duplicate_ids:

        errors.append(
            f"Duplicate IDs found: "
            f"{duplicate_ids}"
        )

    # ========================================================
    # CHECK DUPLICATE TITLES
    # ========================================================

    titles = [
        (
            paper.get("title") or ""
        ).strip().lower()
        for paper in papers
    ]

    duplicate_titles = [
        title
        for title, count in Counter(titles).items()
        if title and count > 1
    ]

    if duplicate_titles:

        errors.append(
            "Duplicate titles found: "
            f"{duplicate_titles}"
        )

    # ========================================================
    # VALIDATE EACH PAPER
    # ========================================================

    for index, paper in enumerate(
        papers,
        start=1
    ):

        paper_id = paper.get(
            "id",
            f"record_{index}"
        )

        # ----------------------------------------------------
        # Required fields
        # ----------------------------------------------------

        for field in REQUIRED_FIELDS:

            if field not in paper:

                errors.append(
                    f"{paper_id}: "
                    f"missing field '{field}'"
                )

            elif paper[field] is None:

                errors.append(
                    f"{paper_id}: "
                    f"field '{field}' is None"
                )

        # ----------------------------------------------------
        # ID validation
        # ----------------------------------------------------

        if not isinstance(
            paper.get("id"),
            str
        ):

            errors.append(
                f"{paper_id}: "
                "id must be a string"
            )

        # ----------------------------------------------------
        # Title validation
        # ----------------------------------------------------

        title = paper.get("title")

        if not isinstance(
            title,
            str
        ):

            errors.append(
                f"{paper_id}: "
                "title is not a string"
            )

        elif not title.strip():

            errors.append(
                f"{paper_id}: "
                "title is empty"
            )

        # ----------------------------------------------------
        # Domain validation
        # ----------------------------------------------------

        domains = paper.get(
            "domains"
        )

        if not isinstance(
            domains,
            list
        ):

            errors.append(
                f"{paper_id}: "
                "domains should be a list"
            )

        else:

            if not domains:

                errors.append(
                    f"{paper_id}: "
                    "domains list is empty"
                )

            # Check every domain
            for domain in domains:

                if domain not in VALID_DOMAINS:

                    errors.append(
                        f"{paper_id}: "
                        f"invalid domain "
                        f"'{domain}'"
                    )

            # Check duplicate domains
            if len(domains) != len(
                set(domains)
            ):

                errors.append(
                    f"{paper_id}: "
                    "duplicate domains found"
                )

        # ----------------------------------------------------
        # Year validation
        # ----------------------------------------------------

        if paper.get("year") != 2026:

            errors.append(
                f"{paper_id}: "
                f"year is "
                f"{paper.get('year')}, "
                "expected 2026"
            )

        # ----------------------------------------------------
        # Authors validation
        # ----------------------------------------------------

        if "authors" in paper:

            if not isinstance(
                paper["authors"],
                list
            ):

                errors.append(
                    f"{paper_id}: "
                    "authors should be a list"
                )

        # ----------------------------------------------------
        # Models validation
        # ----------------------------------------------------

        if "models" in paper:

            if not isinstance(
                paper["models"],
                list
            ):

                errors.append(
                    f"{paper_id}: "
                    "models should be a list"
                )

        # ----------------------------------------------------
        # Technologies validation
        # ----------------------------------------------------

        if "technologies" in paper:

            if not isinstance(
                paper["technologies"],
                list
            ):

                errors.append(
                    f"{paper_id}: "
                    "technologies should be a list"
                )

        # ----------------------------------------------------
        # Limitations validation
        # ----------------------------------------------------

        if "limitations" in paper:

            if not isinstance(
                paper["limitations"],
                list
            ):

                errors.append(
                    f"{paper_id}: "
                    "limitations should be a list"
                )

        # ----------------------------------------------------
        # Keywords validation
        # ----------------------------------------------------

        if "keywords" in paper:

            if not isinstance(
                paper["keywords"],
                list
            ):

                errors.append(
                    f"{paper_id}: "
                    "keywords should be a list"
                )

        # ----------------------------------------------------
        # Source verification validation
        # ----------------------------------------------------

        if "source_verification" in paper:

            if not isinstance(
                paper["source_verification"],
                dict
            ):

                errors.append(
                    f"{paper_id}: "
                    "source_verification "
                    "should be an object"
                )

    # ========================================================
    # DOMAIN COUNTS
    # ========================================================

    domain_counts = Counter()

    for paper in papers:

        for domain in paper.get(
            "domains",
            []
        ):

            domain_counts[domain] += 1

    print("Papers by domain:")

    for domain in sorted(
        VALID_DOMAINS
    ):

        count = domain_counts.get(
            domain,
            0
        )

        print(
            f"  {domain}: "
            f"{count}"
        )

        expected = EXPECTED_DOMAIN_COUNTS.get(
            domain,
            0
        )

        if count != expected:

            errors.append(
                f"{domain}: expected "
                f"{expected} papers but found "
                f"{count}"
            )

    # ========================================================
    # DOMAIN ASSIGNMENT COUNT
    # ========================================================

    total_domain_assignments = sum(
        domain_counts.values()
    )

    print(
        f"\nTotal domain assignments: "
        f"{total_domain_assignments}"
    )

    if total_domain_assignments != 24:

        errors.append(
            "Expected 24 total domain "
            f"assignments but found "
            f"{total_domain_assignments}"
        )

    # ========================================================
    # RESULT
    # ========================================================

    print(
        "\n======================================"
    )

    if errors:

        print(
            "VALIDATION FAILED"
        )

        print(
            "======================================\n"
        )

        print(
            f"Errors found: "
            f"{len(errors)}\n"
        )

        for error in errors:

            print(
                f"❌ {error}"
            )

    else:

        print(
            "VALIDATION SUCCESSFUL"
        )

        print(
            "======================================"
        )

        print(
            f"\nAll {EXPECTED_UNIQUE_PAPERS} "
            "unique papers passed validation."
        )

        print(
            "\nChecks passed:"
        )

        print(
            "  ✓ 22 unique papers present"
        )

        print(
            "  ✓ No duplicate IDs"
        )

        print(
            "  ✓ No duplicate titles"
        )

        print(
            "  ✓ All required fields present"
        )

        print(
            "  ✓ All domains valid"
        )

        print(
            "  ✓ All papers are from 2026"
        )

        print(
            "  ✓ Domains are stored as lists"
        )

        print(
            "  ✓ Domain counts are correct"
        )

        print(
            "  ✓ 24 total domain assignments"
        )

        print(
            "  ✓ Titles are valid"
        )

        print(
            "  ✓ Keywords are lists"
        )

    print()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()