from typing import Any, Dict, Optional

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


def success_response(
    data: Any = None,
    message: str = "Operation completed successfully",
    status_code: int = 200,
) -> JSONResponse:
    """Standardized success response wrapper."""

    content = {
        "status": "success",
        "message": message,
        "data": data if data is not None else {},
    }

    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(content),
    )


def error_response(
    message: str = "An error occurred",
    status_code: int = 400,
    errors: Optional[Any] = None,
) -> JSONResponse:
    """Standardized error response wrapper."""

    content: Dict[str, Any] = {
        "status": "error",
        "message": message,
    }

    if errors is not None:
        content["errors"] = errors

    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(content),
    )