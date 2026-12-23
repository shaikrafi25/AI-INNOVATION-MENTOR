from fastapi import APIRouter
from pydantic import BaseModel

from app.services.rag_service import rag_service
from app.utils.response import error_response

router = APIRouter(
    prefix="/rag",
    tags=["RAG"],
)


class ProjectRequest(BaseModel):
    project_description: str


@router.post("/analyze")
async def analyze_project(request: ProjectRequest):
    if not request.project_description or not request.project_description.strip():
        return error_response(
            message="Project description cannot be empty.",
            status_code=400,
        )

    try:
        result = await rag_service.analyze_project(
            request.project_description.strip()
        )
    except Exception as error:
        return error_response(
            message=f"RAG analysis failed: {error}",
            status_code=502,
        )

    if result.get("status") == "error":
        err_msg = str(result.get("error", "RAG analysis failed"))
        is_quota = "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg or "quota" in err_msg.lower()
        return error_response(
            message=err_msg,
            status_code=429 if is_quota else 502,
        )

    return result
