# app/schemas/report.py

"""
Pydantic Schemas for Step 7: Report Generation Subsystem.
Defines normalized report models and request payloads for PDF and DOCX generation.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ReportGenerateRequest(BaseModel):
    """
    Request body for generating a PDF or DOCX report.
    Can accept either a stored project_id or direct project_data dictionary.
    """
    project_id: Optional[str] = Field(None, description="Optional stored project ID to retrieve from storage")
    project_data: Optional[Dict[str, Any]] = Field(None, description="Direct project analysis document from /project/analyze")


# ============================================================
# NORMALIZED REPORT DATA STRUCTURES
# ============================================================

class ReportMetadata(BaseModel):
    title: str = "AI Innovation Mentor Analysis Report"
    project_id: Optional[str] = None
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"))
    report_type: str = "Comprehensive Technical Evaluation & Roadmap"
    app_name: str = "AI Innovation Mentor Platform"
    app_version: str = "1.0.0"


class ProjectOverview(BaseModel):
    title: str
    original_description: str
    domain: str
    detected_domain: Optional[str] = None
    domain_source: Optional[str] = None
    project_goal: str = ""


class ExecutiveSummary(BaseModel):
    summary_text: str = ""
    feasibility_score: Optional[int] = None
    innovation_highlights: List[str] = Field(default_factory=list)
    final_recommendation: str = ""


class PaperItem(BaseModel):
    title: str
    paper_id: Optional[str] = None
    authors: Optional[str] = None
    year: Optional[str] = None
    domain: Optional[str] = None
    url: Optional[str] = None
    summary: Optional[str] = None


class DatasetItem(BaseModel):
    name: str
    dataset_id: Optional[str] = None
    domain: Optional[str] = None
    task: Optional[str] = None
    source_url: Optional[str] = None
    description: Optional[str] = None


class AlgorithmItem(BaseModel):
    name: str
    algorithm_id: Optional[str] = None
    category: Optional[str] = None
    complexity: Optional[str] = None
    problem_types: Optional[str] = None
    applications: Optional[str] = None
    source: str = "knowledge_base"
    rationale: Optional[str] = None


class TechnologyItem(BaseModel):
    name: str
    category: Optional[str] = None
    purpose: Optional[str] = None
    reason: Optional[str] = None
    relationship_to_algorithm: Optional[str] = None
    source: str = "implementation_reasoning"


class ComplexityFactorItem(BaseModel):
    factor: str
    score: float
    weight: float
    reason: str


class ComplexityReport(BaseModel):
    score: float = 50.0
    level: str = "Moderate"
    effort_min_hours: int = 60
    effort_max_hours: int = 120
    effort_weeks: str = "4-6 weeks"
    factors: List[ComplexityFactorItem] = Field(default_factory=list)
    key_challenges: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)


class PhaseReport(BaseModel):
    phase_id: str
    phase_number: int
    name: str
    objective: str
    duration: str
    duration_min_hours: Optional[int] = None
    duration_max_hours: Optional[int] = None
    tasks: List[str] = Field(default_factory=list)
    deliverables: List[str] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)
    validation: List[str] = Field(default_factory=list)
    milestone: Optional[str] = None


class MilestoneReport(BaseModel):
    milestone_id: str
    name: str
    target_phase: str
    criteria: str


class RiskReport(BaseModel):
    risk: str
    phase: str
    mitigation: str


class RoadmapReport(BaseModel):
    project_goal: str = ""
    total_estimated_duration: str = ""
    total_hours_min: int = 0
    total_hours_max: int = 0
    phases: List[PhaseReport] = Field(default_factory=list)
    milestones: List[MilestoneReport] = Field(default_factory=list)
    deliverables: List[str] = Field(default_factory=list)
    source: str = "deterministic_fallback"


class TraceabilityReport(BaseModel):
    domain: str = ""
    paper_ids: List[str] = Field(default_factory=list)
    dataset_ids: List[str] = Field(default_factory=list)
    algorithm_ids: List[str] = Field(default_factory=list)
    similar_project_ids: List[str] = Field(default_factory=list)
    complexity_score: Optional[float] = None
    complexity_level: Optional[str] = None
    algorithm_retrieval_mode: Optional[str] = None
    paper_retrieval_mode: Optional[str] = None


class NormalizedReport(BaseModel):
    """
    Unified, single normalized data model used by both PDF and DOCX generators.
    Tolerates missing optional fields without crashing.
    """
    metadata: ReportMetadata = Field(default_factory=ReportMetadata)
    project_overview: ProjectOverview
    executive_summary: ExecutiveSummary = Field(default_factory=ExecutiveSummary)
    papers: List[PaperItem] = Field(default_factory=list)
    datasets: List[DatasetItem] = Field(default_factory=list)
    algorithms: List[AlgorithmItem] = Field(default_factory=list)
    technologies: List[TechnologyItem] = Field(default_factory=list)
    complexity: ComplexityReport = Field(default_factory=ComplexityReport)
    roadmap: RoadmapReport = Field(default_factory=RoadmapReport)
    validation_strategy: List[str] = Field(default_factory=list)
    risks: List[RiskReport] = Field(default_factory=list)
    traceability: TraceabilityReport = Field(default_factory=TraceabilityReport)
    next_steps: List[str] = Field(default_factory=list)
