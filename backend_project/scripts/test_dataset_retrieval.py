import asyncio

from app.services.vector_service import vector_service


TEST_QUERIES = [
    (
        "Healthcare AI",
        "I need a dataset for heart disease risk prediction using machine learning"
    ),
    (
        "Computer Vision",
        "I need a dataset for traffic sign classification using computer vision"
    ),
    (
        "Cybersecurity",
        "I need a dataset for network intrusion detection using machine learning"
    ),
    (
        "Education",
        "I need a dataset for student performance prediction"
    ),
    (
        "Natural Language Processing",
        "I need a dataset for text classification and sentiment analysis"
    ),
    (
        "Generative AI",
        "I need a dataset for question answering and retrieval augmented generation"
    ),
    (
        "Agriculture",
        "I need a dataset for plant disease detection using computer vision"
    ),
]


async def test_dataset_retrieval():

    print("=" * 70)
    print("AI INNOVATION MENTOR - MULTI-DOMAIN DATASET RAG TEST")
    print("=" * 70)

    for domain, query in TEST_QUERIES:

        print("\n" + "=" * 70)
        print(f"DOMAIN: {domain}")
        print("=" * 70)

        print("\nQuery:")
        print(query)

        # Search only datasets belonging to the requested domain
        results = await vector_service.search(
            query=query,
            n_results=5,
            document_type="dataset",
            domain=domain
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        print(f"\nRetrieved {len(documents)} results.")

        for i, document in enumerate(documents):

            print("\n" + "-" * 60)

            metadata = (
                metadatas[i]
                if i < len(metadatas)
                else {}
            )

            print(f"Result {i + 1}")
            print(
                f"Name: "
                f"{metadata.get('title', 'Unknown')}"
            )
            print(
                f"Domain: "
                f"{metadata.get('domain', 'Unknown')}"
            )
            print(
                f"Task: "
                f"{metadata.get('task', 'Unknown')}"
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
            print(document[:400])

    print("\n" + "=" * 70)
    print("MULTI-DOMAIN DATASET RAG TEST COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_dataset_retrieval())