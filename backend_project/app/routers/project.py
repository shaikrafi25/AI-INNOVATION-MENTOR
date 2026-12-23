from typing import Optional
from fastapi import APIRouter, Depends, status, Response
from app.schemas.project import ProjectAnalyzeRequest
from app.schemas.report import ReportGenerateRequest
from app.services.project_service import project_service
from app.services.report_service import report_service
from app.services.ppt_service import ppt_service
from app.auth.dependencies import get_current_user, get_current_user_optional
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/project", tags=["Project & AI Recommendations"])


@router.post("/analyze", status_code=status.HTTP_200_OK)
async def analyze_project(
    request: ProjectAnalyzeRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional),
):
    """Analyze a project idea using Member 1's RAG service and match Member 4 papers & datasets."""
    try:
        if not request.description or not request.description.strip():
            return error_response(
                message="Project description cannot be empty. Please provide a description of your project idea.",
                status_code=400,
            )
        user_email = current_user.get("email", "guest@ai-mentor.org") if current_user else "guest@ai-mentor.org"
        title = request.title or (" ".join(request.description.strip().split()[:6]).title() if request.description else "AI Innovation Project")
        result = await project_service.analyze_project(
            title=title,
            description=request.description,
            domain=request.domain,
            user_email=user_email,
        )
        if result.get("analysis", {}).get("status") == "error":
            err_msg = str(result["analysis"].get("error", "LLM analysis failed"))
            is_quota = "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg or "quota" in err_msg.lower()
            http_status = 429 if is_quota else 502
            user_msg = (
                "AI service quota is currently unavailable. Please try again later."
                if is_quota
                else "AI analysis service is temporarily unavailable. Please retry shortly."
            )
            return error_response(
                message=user_msg,
                status_code=http_status,
                errors={"error_type": "quota_exhausted" if is_quota else "upstream_error"},
            )
        return success_response(
            data=result,
            message="Project analyzed successfully",
        )
    except Exception as e:
        return error_response(message=f"Failed to analyze project: {str(e)}", status_code=500)


@router.get("/history")
async def get_project_history(current_user: dict = Depends(get_current_user)):
    """Retrieve history of analyzed projects for authenticated user."""
    try:
        user_email = current_user.get("email", "anonymous@user.com")
        history = await project_service.get_project_history(user_email=user_email)
        return success_response(
            data=history,
            message="Project history retrieved successfully",
        )
    except Exception as e:
        return error_response(message=f"Failed to fetch history: {str(e)}", status_code=500)


async def _resolve_project_data(request: ReportGenerateRequest):
    """Resolve project data from direct payload or stored project ID."""
    if request.project_data:
        return request.project_data, None
    if request.project_id:
        project_data = await project_service.get_project_by_id(request.project_id)
        if not project_data:
            return None, error_response(
                message=f"Project with ID '{request.project_id}' not found.",
                status_code=404,
            )
        return project_data, None
    return None, error_response(
        message="Either 'project_id' or 'project_data' must be supplied to generate a report.",
        status_code=400,
    )


@router.post("/report/pdf")
async def generate_project_pdf_report(
    request: ReportGenerateRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional),
):
    """
    Generate and download a comprehensive academic-grade PDF project report.
    Accepts either 'project_data' payload or 'project_id' to retrieve from storage.
    """
    try:
        project_data, err = await _resolve_project_data(request)
        if err:
            return err

        content_bytes, filename, media_type = report_service.build_report(project_data, report_format="pdf")
        return Response(
            content=content_bytes,
            media_type=media_type,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Content-Type": media_type
            }
        )
    except Exception as e:
        return error_response(message=f"Failed to generate PDF report: {str(e)}", status_code=500)


@router.post("/report/docx")
async def generate_project_docx_report(
    request: ReportGenerateRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional),
):
    """
    Generate and download a comprehensive structured Word (.docx) project report.
    Accepts either 'project_data' payload or 'project_id' to retrieve from storage.
    """
    try:
        project_data, err = await _resolve_project_data(request)
        if err:
            return err

        content_bytes, filename, media_type = report_service.build_report(project_data, report_format="docx")
        return Response(
            content=content_bytes,
            media_type=media_type,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Content-Type": media_type
            }
        )
    except Exception as e:
        return error_response(message=f"Failed to generate DOCX report: {str(e)}", status_code=500)


@router.post("/report/pptx")
@router.post("/report/ppt")
async def generate_project_pptx_presentation(
    request: ReportGenerateRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional),
):
    """
    Generate and download a professional 16-slide academic PowerPoint (.pptx) presentation.
    Accepts either 'project_data' payload or 'project_id' to retrieve from storage.
    """
    try:
        project_data, err = await _resolve_project_data(request)
        if err:
            return err

        content_bytes, filename, media_type = ppt_service.build_presentation(project_data)
        return Response(
            content=content_bytes,
            media_type=media_type,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Content-Type": media_type
            }
        )
    except Exception as e:
        return error_response(message=f"Failed to generate PPTX presentation: {str(e)}", status_code=500)

