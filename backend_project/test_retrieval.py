import asyncio

from app.services.vector_service import vector_service


async def test_retrieval():

    print("=" * 60)
    print("CHROMADB RETRIEVAL TEST")
    print("=" * 60)

    query = "transformer attention mechanism for natural language processing"

    print(f"\nQuery:")
    print(query)

    results = await vector_service.search(
        query=query,
        n_results=3
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    print(f"\nRetrieved {len(documents)} papers.\n")

    for i, document in enumerate(documents):

        print("-" * 60)

        metadata = metadatas[i] if i < len(metadatas) else {}

        print(f"Result {i + 1}")
        print(f"Title: {metadata.get('title', 'Unknown')}")
        print(f"Domain: {metadata.get('domain', 'Unknown')}")
        print(f"Year: {metadata.get('year', 'Unknown')}")

        if i < len(distances):
            print(f"Distance: {distances[i]}")

        print("\nContent:")
        print(document[:500])

    print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(test_retrieval())