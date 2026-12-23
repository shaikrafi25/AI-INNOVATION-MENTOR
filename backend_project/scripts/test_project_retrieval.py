import asyncio

from app.services.vector_service import vector_service


async def test_project_retrieval():

    print("=" * 60)
    print("PROJECT IDEA CHROMADB RETRIEVAL TEST")
    print("=" * 60)

    # ==========================================================
    # TEST QUERY
    # ==========================================================

    query = "I want an intermediate computer vision project using deep learning"

    print("\nQuery:")
    print(query)

    # ==========================================================
    # SEARCH ONLY PROJECT DOCUMENTS
    # ==========================================================

    results = await vector_service.search(
        query=query,
        n_results=5,
        document_type="project"
    )

    # ==========================================================
    # EXTRACT RESULTS
    # ==========================================================

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    print(f"\nRetrieved {len(documents)} project results.\n")

    # ==========================================================
    # DISPLAY RESULTS
    # ==========================================================

    for i, document in enumerate(documents):

        print("-" * 60)

        metadata = (
            metadatas[i]
            if i < len(metadatas)
            else {}
        )

        print(f"Result {i + 1}")

        print(
            f"Project ID: "
            f"{metadata.get('project_id', 'Unknown')}"
        )

        print(
            f"Title: "
            f"{metadata.get('title', 'Unknown')}"
        )

        print(
            f"Domain: "
            f"{metadata.get('domain', 'Unknown')}"
        )

        print(
            f"Difficulty: "
            f"{metadata.get('difficulty', 'Unknown')}"
        )

        print(
            f"Type: "
            f"{metadata.get('type', 'Unknown')}"
        )

        if i < len(distances):
            print(
                f"Distance: "
                f"{distances[i]}"
            )

        print("\nContent:")
        print(document[:500])

    # ==========================================================
    # COMPLETION
    # ==========================================================

    print("\n" + "=" * 60)
    print("PROJECT RETRIEVAL TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_project_retrieval())