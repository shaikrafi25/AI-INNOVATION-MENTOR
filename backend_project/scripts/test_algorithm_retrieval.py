import asyncio

from app.services.vector_service import vector_service


async def test_algorithm_retrieval():

    print("=" * 60)
    print("ALGORITHM CHROMADB RETRIEVAL TEST")
    print("=" * 60)

    query = "Which algorithm should I use for image classification?"

    print("\nQuery:")
    print(query)

    results = await vector_service.search(
        query=query,
        n_results=5
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    print(f"\nRetrieved {len(documents)} results.\n")

    for i, document in enumerate(documents):

        print("-" * 60)

        metadata = metadatas[i] if i < len(metadatas) else {}

        print(f"Result {i + 1}")
        print(f"Name: {metadata.get('name', 'Unknown')}")
        print(f"Category: {metadata.get('category', 'Unknown')}")
        print(f"Complexity: {metadata.get('complexity', 'Unknown')}")
        print(f"Type: {metadata.get('type', 'Unknown')}")

        if i < len(distances):
            print(f"Distance: {distances[i]}")

        print("\nContent:")
        print(document[:500])

    print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(test_algorithm_retrieval())