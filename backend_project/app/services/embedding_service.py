import asyncio
import logging
from typing import Optional
from google import genai

from app.config import settings

logger = logging.getLogger("app.services.embedding_service")


class EmbeddingService:
    """Service for generating text embeddings using Gemini."""

    def __init__(self):
        self._client: Optional[genai.Client] = None
        self.model = "gemini-embedding-001"

    def _get_client(self) -> genai.Client:
        if not settings.GEMINI_API_KEY or not settings.GEMINI_API_KEY.strip():
            raise ValueError("GEMINI_API_KEY is missing. Add it to backend_project/.env.")
        if self._client is None:
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY.strip())
        return self._client

    async def generate_embedding(self, text: str):
        try:
            client = self._get_client()
            response = await asyncio.to_thread(
                client.models.embed_content,
                model=self.model,
                contents=text,
            )
            return response.embeddings[0].values
        except Exception as e:
            logger.exception("Embedding generation failed")
            raise RuntimeError(f"Embedding Error: {str(e)}") from e


embedding_service = EmbeddingService()
