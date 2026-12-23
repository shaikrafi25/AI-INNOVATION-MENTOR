import asyncio

from app.services.project_service import project_service


async def test_knowledge_retrieval():

    print("=" * 60)
    print("AI INNOVATION MENTOR - KNOWLEDGE RETRIEVAL TEST")
    print("=" * 60)

    title = "AI-Based Crop Disease Detection"

    description = """
    I want to build an intermediate computer vision project
    that detects crop diseases from leaf images using deep
    learning and recommends suitable datasets and algorithms.
    """

    domain = "Computer Vision"

    query = f"""
    Project Title:
    {title}

    Project Description:
    {description}

    Project Domain:
    {domain}

    Find similar projects, suitable algorithms,
    relevant datasets, and research papers.
    """

    print("\nQuery:")
    print(query)

    # ==========================================================
    # RETRIEVE KNOWLEDGE
    # ==========================================================

    knowledge = await project_service._retrieve_knowledge(
        query=query
    )

    # ==========================================================
    # SIMILAR PROJECTS
    # ==========================================================

    similar_projects = knowledge.get(
        "similar_projects",
        []
    )

    print("\n" + "=" * 60)
    print("SIMILAR PROJECTS")
    print("=" * 60)

    print(
        f"Retrieved: {len(similar_projects)}"
    )

    for i, item in enumerate(
        similar_projects,
        start=1
    ):

        metadata = item.get(
            "metadata",
            {}
        )

        print("\n" + "-" * 60)

        print(
            f"Result {i}"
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
            f"Distance: "
            f"{item.get('distance', 'Unknown')}"
        )

    # ==========================================================
    # ALGORITHMS
    # ==========================================================

    algorithms = knowledge.get(
        "recommended_algorithms",
        []
    )

    print("\n" + "=" * 60)
    print("RECOMMENDED ALGORITHMS")
    print("=" * 60)

    print(
        f"Retrieved: {len(algorithms)}"
    )

    for i, item in enumerate(
        algorithms,
        start=1
    ):

        metadata = item.get(
            "metadata",
            {}
        )

        print("\n" + "-" * 60)

        print(
            f"Result {i}"
        )

        print(
            f"Name: "
            f"{metadata.get('name', 'Unknown')}"
        )

        print(
            f"Category: "
            f"{metadata.get('category', 'Unknown')}"
        )

        print(
            f"Distance: "
            f"{item.get('distance', 'Unknown')}"
        )

        print("\nContent:")

        print(
            item.get(
                "content",
                ""
            )[:300]
        )

    # ==========================================================
    # DATASETS
    # ==========================================================

    datasets = knowledge.get(
        "relevant_datasets",
        []
    )

    print("\n" + "=" * 60)
    print("RELEVANT DATASETS")
    print("=" * 60)

    print(
        f"Retrieved: {len(datasets)}"
    )

    for i, item in enumerate(
        datasets,
        start=1
    ):

        metadata = item.get(
            "metadata",
            {}
        )

        print("\n" + "-" * 60)

        print(
            f"Result {i}"
        )

        print(
            f"Name: "
            f"{metadata.get('name', 'Unknown')}"
        )

        print(
            f"Domain: "
            f"{metadata.get('domain', 'Unknown')}"
        )

        print(
            f"Distance: "
            f"{item.get('distance', 'Unknown')}"
        )

        print("\nContent:")

        print(
            item.get(
                "content",
                ""
            )[:300]
        )

    # ==========================================================
    # RESEARCH PAPERS
    # ==========================================================

    papers = knowledge.get(
        "relevant_papers",
        []
    )

    print("\n" + "=" * 60)
    print("RELEVANT RESEARCH PAPERS")
    print("=" * 60)

    print(
        f"Retrieved: {len(papers)}"
    )

    for i, item in enumerate(
        papers,
        start=1
    ):

        metadata = item.get(
            "metadata",
            {}
        )

        print("\n" + "-" * 60)

        print(
            f"Result {i}"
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
            f"Year: "
            f"{metadata.get('year', 'Unknown')}"
        )

        print(
            f"Distance: "
            f"{item.get('distance', 'Unknown')}"
        )

    # ==========================================================
    # FINAL SUMMARY
    # ==========================================================

    print("\n" + "=" * 60)
    print("KNOWLEDGE RETRIEVAL SUMMARY")
    print("=" * 60)

    print(
        f"Projects   : {len(similar_projects)}"
    )

    print(
        f"Algorithms : {len(algorithms)}"
    )

    print(
        f"Datasets   : {len(datasets)}"
    )

    print(
        f"Papers     : {len(papers)}"
    )

    print("=" * 60)
    print("KNOWLEDGE RETRIEVAL TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(
        test_knowledge_retrieval()
    )