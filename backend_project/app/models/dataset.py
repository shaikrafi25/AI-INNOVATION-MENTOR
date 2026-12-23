from datetime import datetime, timezone
from typing import Optional, List
from pydantic import BaseModel, Field


class DatasetModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    name: str
    description: str
    domain: str
    source_url: str
    tags: List[str] = Field(default_factory=list)
    uploaded_by: str = "Member 4"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Config:
        populate_by_name = True
