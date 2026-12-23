from pydantic import BaseModel
from typing import Optional, List


class PaperUploadRequest(BaseModel):
    title: str
    authors: List[str]
    abstract: str
    domain: str
    year: int
    url: Optional[str] = None
    doi: Optional[str] = None


class PaperSearchRequest(BaseModel):
    query: str
    domain: Optional[str] = None


class PaperResponse(BaseModel):
    id: str
    title: str
    authors: List[str]
    abstract: str
    domain: str
    year: int
    url: Optional[str] = None
    doi: Optional[str] = None
    uploaded_by: str
