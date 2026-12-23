import asyncio
import json
from pathlib import Path

from app.services.vector_service import vector_service


PAPERS_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "papers.json"
)


async def index_all_papers():

    print("=" * 60)
    print("AI INNOVATION MENTOR - PAPER INDEXING")
    print("=" * 60)

    if not PAPERS_FILE.exists():
        print(f"ERROR: Papers file not found: {PAPERS_FILE}")
        return

    try:
        with open(
            PAPERS_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            raw_papers = json.load(file)

    except Exception as error:
        print(f"ERROR: Could not read papers.json: {error}")
        return

    papers = []

    for index, paper in enumerate(raw_papers):

        title = paper.get("title", "").strip()

        if not title:
            continue

        paper_id = paper.get(
            "id",
            f"openalex_paper_{index + 1}"
        )

        paper_id = str(paper_id).replace("/", "_")

        authors = paper.get("authors", [])

        if not isinstance(authors, list):
            authors = [str(authors)]

        abstract = paper.get("abstract", "")

        if not abstract:
            abstract = (
                f"Research paper about "
                f"{paper.get('source_topic', 'artificial intelligence')}."
            )

        normalized_paper = {
            "id": paper_id,
            "title": title,
            "authors": authors,
            "abstract": abstract,
            "domain": paper.get(
                "source_topic",
                "Artificial Intelligence"
            ),
            "year": paper.get("publication_year", ""),
            "url": paper.get("paper_url", ""),
        }

        papers.append(normalized_paper)

    print(f"\nFound {len(papers)} papers.")

    if not papers:
        print("No papers found.")
        return

    indexed = 0

    for paper in papers:

        paper_id = paper["id"]
        title = paper["title"]
        abstract = paper["abstract"]

        print(f"\nIndexing: {title}")

        text = f"""
Title:
{title}

Authors:
{", ".join(paper.get("authors", []))}

Domain:
{paper.get("domain", "")}

Year:
{paper.get("year", "")}

Abstract:
{abstract}
"""

        metadata = {
            "type": "paper",
            "paper_id": str(paper_id),
            "title": title,
            "domain": paper.get("domain", ""),
            "year": str(paper.get("year", "")),
            "url": paper.get("url", "")
        }

        try:

            await vector_service.add_document(
                document_id=paper_id,
                text=text,
                metadata=metadata
            )

            indexed += 1

            print("✓ Indexed successfully")

        except Exception as error:

            print(f"✗ Failed: {error}")

    print("\n" + "=" * 60)
    print("INDEXING COMPLETE")
    print(f"Successfully indexed: {indexed}/{len(papers)}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(index_all_papers())