import asyncio

from app.services.embedding_service import embedding_service
from app.vector_db.chroma_db import collection


async def semantic_search(query: str, top_k: int = 5):
    """Search ChromaDB using the same Gemini embedding model used for indexing."""

    # Generate the query embedding using Gemini
    query_embedding = await embedding_service.generate_embedding(query)

    # Search using the generated embedding
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    return results


def display_results(results):
    """Display the search results."""

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    if not documents:
        print("\nNo results found.")
        return

    print(f"\nFound {len(documents)} semantically relevant records:\n")

    for index, document in enumerate(documents):
        print("=" * 70)
        print(f"Result {index + 1}")

        if index < len(distances):
            print(f"Distance: {distances[index]:.4f}")

        metadata = (
            metadatas[index]
            if index < len(metadatas) and metadatas[index]
            else {}
        )

        title = (
            metadata.get("title")
            or metadata.get("paper_title")
            or metadata.get("name")
            or "Title not available"
        )

        print(f"Title: {title}")

        if metadata:
            print(f"Metadata: {metadata}")

        print("\nContent:")
        print(document[:700])

    print("=" * 70)


async def main():
    print("=" * 70)
    print("GEMINI SEMANTIC RESEARCH SEARCH")
    print("=" * 70)

    try:
        total_records = collection.count()

        print(f"\nConnected to ChromaDB.")
        print(f"Total records available: {total_records}")

        query = input(
            "\nEnter your research query: "
        ).strip()

        if not query:
            print("Query cannot be empty.")
            return

        print("\nGenerating Gemini query embedding...")

        results = await semantic_search(
            query=query,
            top_k=5
        )

        display_results(results)

    except Exception as error:
        print("\nAn error occurred:")
        print(error)


if __name__ == "__main__":
    asyncio.run(main())