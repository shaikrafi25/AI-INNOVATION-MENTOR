# app/services/llm_service.py

import asyncio
import logging
from typing import Optional

from google import genai
from google.genai import types

from app.config import settings


logger = logging.getLogger("app.services.llm_service")


class LLMService:
    """
    Service for interacting with Google's Gemini models.

    Uses lazy client initialization, non-blocking thread execution,
    and retry handling for temporary Gemini errors (503/timeout/high demand).
    """

    def __init__(self):
        self._client: Optional[genai.Client] = None
        self.model = settings.GEMINI_MODEL
        self.max_retries = 3
        self.initial_retry_delay = 2

    def _get_client(self) -> genai.Client:
        if not settings.GEMINI_API_KEY or not settings.GEMINI_API_KEY.strip():
            raise ValueError("GEMINI_API_KEY is missing. Add it to backend_project/.env.")
        if self._client is None:
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY.strip())
        return self._client

    async def generate(self, prompt: str, json_mode: bool = True) -> str:
        """
        Generate a response using Gemini without blocking the event loop.
        Automatically retries temporary server errors.
        """
        try:
            client = self._get_client()
        except ValueError as err:
            logger.error("Gemini configuration error: %s", err)
            return f"Error: {err}"

        config_kwargs = {
            "temperature": 0.1,
            "max_output_tokens": 4096,
        }
        if json_mode:
            config_kwargs["response_mime_type"] = "application/json"

        gen_config = types.GenerateContentConfig(**config_kwargs)

        for attempt in range(self.max_retries + 1):
            try:
                logger.info(
                    "Calling Gemini model '%s' (attempt %s/%s)",
                    self.model,
                    attempt + 1,
                    self.max_retries + 1,
                )

                response = await asyncio.to_thread(
                    client.models.generate_content,
                    model=self.model,
                    contents=prompt,
                    config=gen_config,
                )

                if not response.text:
                    raise ValueError("Gemini returned an empty response.")

                logger.info("Gemini response generated successfully.")
                return response.text

            except Exception as e:
                error_message = str(e)
                logger.error(
                    "Gemini request failed on attempt %s/%s: %s",
                    attempt + 1,
                    self.max_retries + 1,
                    error_message,
                )

                is_temporary_error = (
                    "503" in error_message
                    or "UNAVAILABLE" in error_message
                    or "high demand" in error_message.lower()
                    or "temporarily" in error_message.lower()
                    or "timeout" in error_message.lower()
                )

                if not is_temporary_error:
                    logger.exception("Non-retryable Gemini error.")
                    return f"Error: {error_message}"

                if attempt >= self.max_retries:
                    logger.error("Gemini retries exhausted.")
                    return (
                        "Error: Gemini is temporarily unavailable "
                        "after multiple retry attempts. "
                        "Please try again later."
                    )

                delay = self.initial_retry_delay * (2 ** attempt)
                logger.warning("Temporary Gemini error. Retrying in %s seconds...", delay)
                await asyncio.sleep(delay)

        return "Error: Gemini generation failed unexpectedly."


llm_service = LLMService()
