import logging
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import settings

logger = logging.getLogger("uvicorn.error")


class DatabaseManager:
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None

    async def connect_to_database(self):
        logger.info(f"Connecting to MongoDB at {settings.MONGODB_URL}...")
        try:
            self.client = AsyncIOMotorClient(
                settings.MONGODB_URL,
                serverSelectionTimeoutMS=2000,
            )
            self.db = self.client[settings.DATABASE_NAME]
            # Ping the database to confirm connection
            await self.client.admin.command('ping')
            logger.info("Successfully connected to MongoDB.")
        except Exception as e:
            logger.warning(f"MongoDB connection failed: {e}. Running in standalone/memory fallback mode for DB operations.")
            if self.client is not None:
                self.client.close()
            self.client = None
            self.db = None

    async def close_database_connection(self):
        if self.client is not None:
            logger.info("Closing MongoDB connection...")
            self.client.close()
            self.client = None
            self.db = None
            logger.info("MongoDB connection closed.")


db_manager = DatabaseManager()


def get_database() -> Optional[AsyncIOMotorDatabase]:
    return db_manager.db
