from datetime import datetime, timezone
from typing import Optional, List
from pydantic import BaseModel, Field


class PaperModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    title: str
    authors: List[str] = Field(default_factory=list)
    abstract: str
    domain: str
    year: int
    url: Optional[str] = None
    doi: Optional[str] = None
    uploaded_by: str = "Member 4"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Config:
        populate_by_name = True
