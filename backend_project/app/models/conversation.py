from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ConversationModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    user_email: str
    project_id: Optional[str] = None
    messages: List[Dict[str, Any]] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Config:
        populate_by_name = True
