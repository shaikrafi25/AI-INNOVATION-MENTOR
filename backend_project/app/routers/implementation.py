from fastapi import APIRouter
from app.schemas.implementation import ImplementationRequest
from app.integrations.rag_service import rag_service
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/implementation", tags=["Implementation Guidelines"])


@router.post("")
async def generate_implementation(request: ImplementationRequest):
    """Generate implementation steps and blueprint code snippets for a project idea."""
    try:
        impl_data = await rag_service.generate_implementation(
            project_title=request.project_title,
            domain=request.domain,
        )
        return success_response(
            data=impl_data,
            message="Implementation guide generated successfully",
        )
    except Exception as e:
        return error_response(message=f"Implementation guide generation failed: {str(e)}", status_code=500)
