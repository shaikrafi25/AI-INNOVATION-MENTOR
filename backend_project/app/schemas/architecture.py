from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class ArchitectureRequest(BaseModel):
    project_title: str
    domain: str
    target_scale: Optional[str] = "scalable microservices"


class ArchitectureResponse(BaseModel):
    project_title: str
    domain: str
    components: List[Dict[str, Any]]
    data_flow: List[str]
    tech_stack_recommendation: Dict[str, List[str]]
