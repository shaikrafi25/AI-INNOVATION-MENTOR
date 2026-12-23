from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class RoadmapRequest(BaseModel):
    project_title: str
    domain: str
    duration_weeks: Optional[int] = 12


class PhaseItem(BaseModel):
    phase: int
    title: str
    duration: str
    goals: List[str]
    deliverables: List[str]
    phase_id: Optional[str] = None
    name: Optional[str] = None
    objective: Optional[str] = None
    tasks: Optional[List[str]] = None
    dependencies: Optional[List[str]] = None
    validation: Optional[List[str]] = None
    duration_hours: Optional[Dict[str, int]] = None
    milestone: Optional[str] = None


class RoadmapResponse(BaseModel):
    project_title: str
    domain: str
    project_goal: Optional[str] = None
    total_estimated_duration: Optional[str] = None
    total_estimated_hours: Optional[Dict[str, int]] = None
    phases: List[PhaseItem]
    milestones: Optional[List[Dict[str, Any]]] = None
    deliverables: Optional[List[str]] = None
    dependencies: Optional[List[Dict[str, Any]]] = None
    validation_strategy: Optional[List[str]] = None
    risks: Optional[List[Dict[str, Any]]] = None
    evidence: Optional[Dict[str, Any]] = None
    source: Optional[str] = None
