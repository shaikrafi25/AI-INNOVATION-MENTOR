import asyncio

from app.database import db_manager
from app.services.vector_service import vector_service


async def index_datasets():

    print("=" * 60)
    print("AI INNOVATION MENTOR - DATASET INDEXING")
    print("=" * 60)

    # Connect to MongoDB
    await db_manager.connect_to_database()

    db = db_manager.db

    if db is None:
        print("ERROR: MongoDB connection failed.")
        return

    collection = db["datasets"]

    # Get all datasets from MongoDB
    datasets = await collection.find({}).to_list(length=1000)

    print(f"Found {len(datasets)} datasets in MongoDB")

    indexed = 0
    failed = 0

    for dataset in datasets:

        dataset_id = dataset.get("id")

        if not dataset_id:
            print(
                f"ERROR: Dataset has no ID: "
                f"{dataset.get('name', 'Unknown')}"
            )
            failed += 1
            continue

        text = f"""
Dataset Name: {dataset.get("name", "")}
Domain: {dataset.get("domain", "")}
Description: {dataset.get("description", "")}
Task: {dataset.get("task", "")}
Source: {dataset.get("source", "")}
Source URL: {dataset.get("source_url", "")}
"""

        metadata = {
            "type": "dataset",
            "dataset_id": dataset_id,
            "title": dataset.get("name", ""),
            "domain": dataset.get("domain", ""),
            "task": dataset.get("task", "")
        }

        try:

            await vector_service.add_document(
                document_id=dataset_id,
                text=text.strip(),
                metadata=metadata
            )

            indexed += 1

            print(
                f"[{indexed}/{len(datasets)}] "
                f"Indexed: {dataset.get('name', 'Unknown')}"
            )

        except Exception as e:

            failed += 1

            print(
                f"ERROR indexing {dataset_id}: {e}"
            )

    print("-" * 60)
    print(f"Successfully indexed: {indexed}/{len(datasets)}")
    print(f"Failed: {failed}")

    print("=" * 60)
    print("DATASET INDEXING COMPLETED")
    print("=" * 60)

    await db_manager.close_database_connection()


if __name__ == "__main__":
    asyncio.run(index_datasets())