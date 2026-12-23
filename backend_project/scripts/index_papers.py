import asyncio
import logging

from app.database import db_manager, get_database
from app.services.vector_service import vector_service


logging.basicConfig(level=logging.INFO)

COLLECTION_NAME = "research_papers"


async def index_papers():

    print("=" * 60)
    print("AI INNOVATION MENTOR - PAPER INDEXING")
    print("=" * 60)

    # ---------------------------------------------------------
    # Connect to MongoDB
    # ---------------------------------------------------------

    try:

        await db_manager.connect_to_database()

        db = get_database()

    except Exception as e:

        print("\nERROR: MongoDB connection failed.")
        print(f"Reason: {e}")
        return

    if db is None:

        print("\nERROR: MongoDB is not connected.")
        print("Please start MongoDB and try again.")
        return

    # ---------------------------------------------------------
    # Load papers
    # ---------------------------------------------------------

    collection = db[COLLECTION_NAME]

    papers = await collection.find({}).to_list(length=None)

    print(f"\nFound {len(papers)} papers in MongoDB")
    print("-" * 60)

    if not papers:

        print("ERROR: No papers found in MongoDB.")
        await db_manager.close_database_connection()
        return

    indexed = 0
    failed = 0

    # ---------------------------------------------------------
    # Index every paper into ChromaDB
    # ---------------------------------------------------------

    for paper in papers:

        paper_id = paper.get("id")

        if not paper_id:

            print("ERROR: Paper without ID found.")
            failed += 1
            continue

        title = paper.get("title", "")

        authors = paper.get("authors", [])

        if isinstance(authors, list):

            authors_text = ", ".join(
                str(author)
                for author in authors
            )

        else:

            authors_text = str(authors)

        abstract = paper.get(
            "abstract",
            ""
        )

        domain = paper.get(
            "domain",
            ""
        )

        year = paper.get(
            "year",
            ""
        )

        url = paper.get(
            "url",
            ""
        )

        doi = paper.get(
            "doi",
            ""
        )

        # -----------------------------------------------------
        # Searchable paper text
        # -----------------------------------------------------

        searchable_text = f"""
Research Paper:

Title:
{title}

Authors:
{authors_text}

Domain:
{domain}

Year:
{year}

DOI:
{doi}

URL:
{url}

Abstract:
{abstract}
""".strip()

        # -----------------------------------------------------
        # ChromaDB metadata
        # -----------------------------------------------------

        metadata = {

            "type": "paper",

            "paper_id": str(
                paper_id
            ),

            "title": str(
                title
            ),

            "domain": str(
                domain
            ),

            "year": str(
                year
            ),

            "authors": authors_text,

            "url": str(
                url
            )
        }

        try:

            await vector_service.add_document(

                document_id=str(
                    paper_id
                ),

                text=searchable_text,

                metadata=metadata
            )

            indexed += 1

            print(
                f"[{indexed}/{len(papers)}] "
                f"Indexed: {title}"
            )

        except Exception as e:

            failed += 1

            print(
                f"ERROR indexing {paper_id}: {e}"
            )

    # ---------------------------------------------------------
    # Close MongoDB
    # ---------------------------------------------------------

    await db_manager.close_database_connection()

    # ---------------------------------------------------------
    # Summary
    # ---------------------------------------------------------

    print("\n" + "=" * 60)
    print("PAPER INDEXING COMPLETED")
    print("=" * 60)

    print(
        f"MongoDB papers : {len(papers)}"
    )

    print(
        f"Successfully indexed : {indexed}"
    )

    print(
        f"Failed               : {failed}"
    )

    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(
        index_papers()
    )