from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List, Union


class ProjectAnalyzeRequest(BaseModel):
    title: Optional[str] = Field(None, description="Title of the proposed project (auto-derived if omitted)")
    description: str = Field(..., description="Detailed description or problem statement of the project idea")
    domain: Optional[str] = Field(None, description="Optional target domain e.g. Computer Vision, NLP, Healthcare")


class ProjectResponse(BaseModel):
    project_id: str
    title: str
    domain: str
    description: str
    analysis: Dict[str, Any]
    datasets: List[Dict[str, Any]]
    papers: List[Dict[str, Any]]
    roadmap: Union[Dict[str, Any], List[Dict[str, Any]]]
    created_at: str
    detected_domain: Optional[str] = None
    normalized_domain: Optional[str] = None
    domain_source: Optional[str] = None
    is_domain_detected: Optional[bool] = None
    paper_retrieval_mode: Optional[str] = None
    papers_retrieved_count: Optional[int] = None
    algorithm_retrieval_mode: Optional[str] = None
    algorithms_retrieved_count: Optional[int] = None
    algorithms: Optional[List[Dict[str, Any]]] = None
    technologies: Optional[List[Dict[str, Any]]] = None
    complexity: Optional[Dict[str, Any]] = None
