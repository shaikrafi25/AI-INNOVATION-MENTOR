import asyncio

from app.database import db_manager


async def check_datasets():

    await db_manager.connect_to_database()

    db = db_manager.db

    if db is None:
        print("ERROR: MongoDB connection failed.")
        return

    collection = db["datasets"]

    datasets = await collection.find(
        {},
        {"_id": 0, "id": 1, "name": 1}
    ).to_list(length=200)

    print("=" * 60)
    print(f"TOTAL DATASETS IN MONGODB: {len(datasets)}")
    print("=" * 60)

    for dataset in datasets:
        print(
            f"{dataset.get('id')} | {dataset.get('name')}"
        )

    await db_manager.close_database_connection()


if __name__ == "__main__":
    asyncio.run(check_datasets())