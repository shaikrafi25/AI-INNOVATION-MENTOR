import asyncio

from app.database import db_manager, get_database
from app.services.vector_service import vector_service


async def index_algorithms():

    print("=" * 60)
    print("AI INNOVATION MENTOR - ALGORITHM INDEXING")
    print("=" * 60)

    # ============================================================
    # CONNECT TO MONGODB
    # ============================================================

    await db_manager.connect_to_database()

    db = get_database()

    if db is None:

        print("ERROR: MongoDB is not connected.")
        return

    # ============================================================
    # LOAD ALGORITHMS
    # ============================================================

    algorithms = await db["algorithms"].find().to_list(
        length=None
    )

    print(
        f"Found {len(algorithms)} algorithms"
    )

    print("-" * 60)

    success = 0
    failed = 0

    # ============================================================
    # INDEX EACH ALGORITHM
    # ============================================================

    for i, algorithm in enumerate(
        algorithms,
        start=1
    ):

        algorithm_id = algorithm.get(
            "id"
        )

        name = algorithm.get(
            "name",
            "Unknown"
        )

        category = algorithm.get(
            "category",
            ""
        )

        problem_types = algorithm.get(
            "problem_types",
            []
        )

        description = algorithm.get(
            "description",
            ""
        )

        advantages = algorithm.get(
            "advantages",
            []
        )

        limitations = algorithm.get(
            "limitations",
            []
        )

        complexity = algorithm.get(
            "complexity",
            ""
        )

        recommended_applications = algorithm.get(
            "recommended_applications",
            []
        )

        technologies = algorithm.get(
            "technologies",
            []
        )

        # ========================================================
        # BUILD SEARCH DOCUMENT
        # ========================================================

        text = f"""
Algorithm Name:
{name}

Category:
{category}

Problem Types:
{", ".join(problem_types)}

Description:
{description}

Advantages:
{", ".join(advantages)}

Limitations:
{", ".join(limitations)}

Complexity:
{complexity}

Recommended Applications:
{", ".join(recommended_applications)}

Technologies:
{", ".join(technologies)}
"""

        # ========================================================
        # RICH METADATA
        # ========================================================

        metadata = {

            "type": "algorithm",

            "algorithm_id": str(algorithm_id) if algorithm_id else "",

            "name": name,

            "domain": str(algorithm.get("domain") or "General AI"),

            "category": category,

            "complexity": complexity,

            # Store important task information
            # as searchable metadata.

            "problem_types": ", ".join(
                problem_types
            ),

            "recommended_applications": ", ".join(
                recommended_applications
            )
        }

        # ========================================================
        # INDEX INTO CHROMADB
        # ========================================================

        try:

            await vector_service.add_document(

                document_id=algorithm_id,

                text=text.strip(),

                metadata=metadata
            )

            print(
                f"[{i}/{len(algorithms)}] "
                f"Indexed: {name}"
            )

            success += 1

        except Exception as e:

            print(
                f"[{i}/{len(algorithms)}] "
                f"FAILED: {name}"
            )

            print(
                f"Error: {e}"
            )

            failed += 1

    # ============================================================
    # SUMMARY
    # ============================================================

    print("-" * 60)

    print(
        f"Successfully indexed: "
        f"{success}/{len(algorithms)}"
    )

    print(
        f"Failed: {failed}"
    )

    print("=" * 60)
    print("ALGORITHM INDEXING COMPLETED")
    print("=" * 60)

    await db_manager.close_database_connection()


if __name__ == "__main__":

    asyncio.run(
        index_algorithms()
    )