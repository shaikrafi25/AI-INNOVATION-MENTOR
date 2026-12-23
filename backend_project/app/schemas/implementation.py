from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class ImplementationRequest(BaseModel):
    project_title: str
    domain: str
    framework: Optional[str] = "PyTorch / FastAPI"


class ImplementationResponse(BaseModel):
    project_title: str
    steps: List[Dict[str, Any]]
    code_snippets: Dict[str, str]
    best_practices: List[str]
