import asyncio
import json
import re
from pathlib import Path

from app.database import db_manager


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "datasets.json"


def generate_dataset_id(name: str) -> str:
    """
    Generate a stable MongoDB ID from the dataset name.

    Example:
    'Heart Disease UCI' -> 'dataset_heart_disease_uci'
    """

    clean_name = name.lower().strip()

    clean_name = re.sub(r"[^a-z0-9]+", "_", clean_name)

    clean_name = clean_name.strip("_")

    return f"dataset_{clean_name}"


async def import_datasets():

    print("=" * 60)
    print("AI INNOVATION MENTOR - DATASET IMPORT")
    print("=" * 60)

    await db_manager.connect_to_database()

    db = db_manager.db

    if db is None:
        print("ERROR: MongoDB connection failed.")
        return

    if not DATA_FILE.exists():
        print(f"ERROR: File not found: {DATA_FILE}")
        return

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        datasets = json.load(f)

    print(f"Found {len(datasets)} datasets in {DATA_FILE}")

    collection = db["datasets"]

    inserted = 0
    updated = 0

    for dataset in datasets:

        # Generate ID because datasets.json does not contain one
        dataset_id = generate_dataset_id(dataset["name"])

        # Add generated ID to the document
        dataset["id"] = dataset_id

        result = await collection.replace_one(
            {"id": dataset_id},
            dataset,
            upsert=True
        )

        if result.upserted_id:
            inserted += 1
        else:
            updated += 1

    print("-" * 60)
    print(f"Inserted : {inserted}")
    print(f"Updated  : {updated}")

    total = await collection.count_documents({})

    print(f"MongoDB datasets count: {total}")

    print("=" * 60)
    print("DATASET IMPORT COMPLETED")
    print("=" * 60)

    await db_manager.close_database_connection()


if __name__ == "__main__":
    asyncio.run(import_datasets())