import asyncio

from app.database import db_manager, get_database


async def main():
    try:
        await db_manager.connect_to_database()

        db = get_database()

        if db is None:
            print("ERROR: MongoDB is not connected.")
            return

        print("DATABASE:", db.name)

        count = await db["research_papers"].count_documents({})

        print("PAPER COUNT:", count)

    except Exception as error:
        print("ERROR:", error)

    finally:
        await db_manager.close_database_connection()


if __name__ == "__main__":
    asyncio.run(main())