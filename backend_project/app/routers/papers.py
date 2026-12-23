from fastapi import APIRouter, Depends, Query, status
from app.schemas.paper import PaperUploadRequest, PaperSearchRequest
from app.integrations.paper_service import paper_service
from app.auth.dependencies import get_current_user
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/papers", tags=["IEEE Papers (Member 4 Data)"])


@router.get("")
async def get_papers(limit: int = Query(default=20, ge=1, le=200)):
    """Retrieve catalog of IEEE research papers."""
    try:
        papers = await paper_service.list_papers(limit=limit)
        return success_response(data=papers, message="Research papers retrieved successfully")
    except Exception as e:
        return error_response(message=str(e), status_code=500)


@router.post("/search")
async def search_papers(request: PaperSearchRequest):
    """Search research papers by query and domain."""
    try:
        results = await paper_service.search_papers(query=request.query, domain=request.domain)
        return success_response(data=results, message="Papers search completed")
    except Exception as e:
        return error_response(message=str(e), status_code=500)


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_paper(
    request: PaperUploadRequest,
    current_user: dict = Depends(get_current_user),
):
    """Upload research paper metadata (for Member 4 data integration)."""
    try:
        paper_data = request.model_dump()
        paper_data["uploaded_by"] = current_user.get("email", "Member 4")
        new_paper = await paper_service.add_paper(paper_data)
        return success_response(
            data=new_paper,
            message="Paper uploaded successfully",
            status_code=201,
        )
    except Exception as e:
        return error_response(message=str(e), status_code=500)
