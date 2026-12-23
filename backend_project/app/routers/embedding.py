from fastapi import APIRouter

from app.services.embedding_service import embedding_service
from app.utils.response import error_response

router = APIRouter(
    prefix="/embedding",
    tags=["Embedding"],
)


@router.post("/test")
async def test_embedding():
    text = "AI-based Crop Disease Detection"

    try:
        embedding = await embedding_service.generate_embedding(text)
    except Exception as error:
        return error_response(message=f"Embedding request failed: {error}", status_code=502)

    return {
        "success": True,
        "model": embedding_service.model,
        "dimensions": len(embedding),
        "first_10_values": embedding[:10],
    }
