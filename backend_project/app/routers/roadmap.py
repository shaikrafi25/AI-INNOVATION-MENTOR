from fastapi import APIRouter
from app.schemas.roadmap import RoadmapRequest
from app.integrations.rag_service import rag_service
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/roadmap", tags=["AI Project Roadmap Generator"])


@router.post("")
async def generate_roadmap(request: RoadmapRequest):
    """Generate a step-by-step development roadmap for a project idea."""
    try:
        roadmap_data = await rag_service.generate_roadmap(
            project_title=request.project_title,
            domain=request.domain,
        )
        return success_response(
            data=roadmap_data,
            message="Roadmap generated successfully",
        )
    except Exception as e:
        return error_response(message=f"Roadmap generation failed: {str(e)}", status_code=500)
