import asyncio
import json
from pathlib import Path

from app.database import db_manager


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "project_ideas.json"


async def import_project_ideas():
    print("=" * 60)
    print("AI INNOVATION MENTOR - PROJECT IDEA IMPORT")
    print("=" * 60)

    # Connect to MongoDB
    await db_manager.connect_to_database()

    db = db_manager.db

    if db is None:
        print("ERROR: MongoDB connection failed.")
        return

    # Load JSON
    if not DATA_FILE.exists():
        print(f"ERROR: File not found: {DATA_FILE}")
        return

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        projects = json.load(f)

    print(f"Found {len(projects)} project ideas in {DATA_FILE}")

    collection = db["project_ideas"]

    # Import/update each project
    inserted = 0
    updated = 0

    for project in projects:

        project_id = project["id"]

        result = await collection.replace_one(
            {"id": project_id},
            project,
            upsert=True
        )

        if result.upserted_id:
            inserted += 1
        else:
            updated += 1

    print("-" * 60)
    print(f"Inserted : {inserted}")
    print(f"Updated  : {updated}")

    # Verify
    total = await collection.count_documents({})

    print(f"MongoDB project_ideas count: {total}")

    print("=" * 60)
    print("PROJECT IDEA IMPORT COMPLETED")
    print("=" * 60)

    await db_manager.close_database_connection()


if __name__ == "__main__":
    asyncio.run(import_project_ideas())