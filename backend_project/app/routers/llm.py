from fastapi import APIRouter

from app.services.llm_service import llm_service
from app.utils.response import error_response

router = APIRouter(
    prefix="/llm",
    tags=["Gemini"],
)


@router.get("/test")
async def test_llm():
    prompt = "Explain Retrieval Augmented Generation (RAG) in simple words."

    try:
        response = await llm_service.generate(prompt, json_mode=False)
    except Exception as error:
        return error_response(message=f"Gemini request failed: {error}", status_code=502)

    if response.startswith("Error:"):
        is_quota = "429" in response or "RESOURCE_EXHAUSTED" in response or "quota" in response.lower()
        return error_response(message=response, status_code=429 if is_quota else 502)

    return {
        "success": True,
        "response": response,
    }
