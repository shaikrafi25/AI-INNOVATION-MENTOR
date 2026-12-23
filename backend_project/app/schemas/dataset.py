from pydantic import BaseModel
from typing import Optional, List


class DatasetUploadRequest(BaseModel):
    name: str
    description: str
    domain: str
    source_url: str
    tags: List[str] = []


class DatasetSearchRequest(BaseModel):
    query: str
    domain: Optional[str] = None


class DatasetResponse(BaseModel):
    id: str
    name: str
    description: str
    domain: str
    source_url: str
    tags: List[str]
    uploaded_by: str
