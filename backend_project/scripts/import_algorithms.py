import asyncio
import json
from pathlib import Path

from app.database import db_manager, get_database
from app.config import settings


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "algorithms.json"


async def import_algorithms():

    print("=" * 60)
    print("AI INNOVATION MENTOR - ALGORITHM IMPORT")
    print("=" * 60)

    if not DATA_FILE.exists():
        print(f"ERROR: File not found: {DATA_FILE}")
        return

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        algorithms = json.load(file)

    print(f"Found {len(algorithms)} algorithms in {DATA_FILE}")
    print("-" * 60)

    # Connect to MongoDB
    await db_manager.connect_to_database()

    db = get_database()

    if db is None:
        print("ERROR: MongoDB connection failed.")
        print("Please make sure MongoDB is running.")
        return

    collection = db["algorithms"]

    inserted = 0
    updated = 0

    for algorithm in algorithms:

        algorithm_id = algorithm["id"]

        result = await collection.update_one(
            {"id": algorithm_id},
            {"$set": algorithm},
            upsert=True
        )

        if result.upserted_id:
            inserted += 1
        else:
            updated += 1

    count = await collection.count_documents({})

    print(f"Inserted : {inserted}")
    print(f"Updated  : {updated}")
    print(f"MongoDB algorithms count: {count}")

    print("=" * 60)
    print("ALGORITHM IMPORT COMPLETED")
    print("=" * 60)

    await db_manager.close_database_connection()


async def main():

    print("=" * 50)
    print("AI Innovation Mentor Backend Configuration")
    print("=" * 50)
    print(f"Project Name : {settings.PROJECT_NAME}")
    print(f"Version      : {settings.VERSION}")
    print(f"Gemini Model : {settings.GEMINI_MODEL}")

    if settings.GEMINI_API_KEY:
        print("Gemini API Key : Loaded Successfully")
    else:
        print("Gemini API Key : Not Loaded")

    print("=" * 50)

    await import_algorithms()


if __name__ == "__main__":
    asyncio.run(main())