from fastapi import APIRouter
from app.schemas.architecture import ArchitectureRequest
from app.integrations.rag_service import rag_service
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/architecture", tags=["AI Architecture Recommendation Engine"])


@router.post("")
async def generate_architecture(request: ArchitectureRequest):
    """Generate system architecture recommendations for a project idea."""
    try:
        arch_data = await rag_service.generate_architecture(
            project_title=request.project_title,
            domain=request.domain,
        )
        return success_response(
            data=arch_data,
            message="Architecture design generated successfully",
        )
    except Exception as e:
        return error_response(message=f"Architecture generation failed: {str(e)}", status_code=500)
