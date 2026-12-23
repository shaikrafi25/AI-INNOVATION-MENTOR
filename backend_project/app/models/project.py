from datetime import datetime, timezone
from typing import Optional, Dict, Any, List, Union
from pydantic import BaseModel, Field


class ProjectModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    user_email: str
    title: str
    domain: str
    description: str
    analysis_result: Dict[str, Any] = Field(default_factory=dict)
    roadmap: Union[Dict[str, Any], List[Dict[str, Any]]] = Field(default_factory=dict)
    architecture: Dict[str, Any] = Field(default_factory=dict)
    implementation: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Config:
        populate_by_name = True
