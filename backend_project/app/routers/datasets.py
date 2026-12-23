from fastapi import APIRouter, Depends, Query, status
from app.schemas.dataset import DatasetUploadRequest, DatasetSearchRequest
from app.integrations.dataset_service import dataset_service
from app.auth.dependencies import get_current_user
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/datasets", tags=["Datasets Catalog (Member 4 Data)"])


@router.get("")
async def get_datasets(limit: int = Query(default=20, ge=1, le=200)):
    """Retrieve catalog of available datasets."""
    try:
        datasets = await dataset_service.list_datasets(limit=limit)
        return success_response(data=datasets, message="Datasets retrieved successfully")
    except Exception as e:
        return error_response(message=str(e), status_code=500)


@router.post("/search")
async def search_datasets(request: DatasetSearchRequest):
    """Search datasets by keyword and domain."""
    try:
        results = await dataset_service.search_datasets(query=request.query, domain=request.domain)
        return success_response(data=results, message="Datasets search completed")
    except Exception as e:
        return error_response(message=str(e), status_code=500)


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_dataset(
    request: DatasetUploadRequest,
    current_user: dict = Depends(get_current_user),
):
    """Upload dataset metadata (for Member 4 data integration)."""
    try:
        dataset_data = request.model_dump()
        dataset_data["uploaded_by"] = current_user.get("email", "Member 4")
        new_dataset = await dataset_service.add_dataset(dataset_data)
        return success_response(
            data=new_dataset,
            message="Dataset uploaded successfully",
            status_code=201,
        )
    except Exception as e:
        return error_response(message=str(e), status_code=500)
