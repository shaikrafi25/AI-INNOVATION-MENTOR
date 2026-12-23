# app/tests/test_report.py

"""
Comprehensive tests for Step 7: Professional Report Generation (PDF & DOCX).

Tests:
1. test_normalize_analysis
2. test_pdf_generation
3. test_docx_generation
4. test_pdf_is_valid (header/footer, %PDF- signature, non-empty)
5. test_docx_is_valid (PK zip signature, reopens with python-docx, non-empty)
6. test_report_contains_project_title
7. test_report_contains_domain
8. test_report_contains_papers
9. test_report_contains_datasets
10. test_report_contains_algorithms
11. test_report_contains_technologies
12. test_report_contains_complexity
13. test_report_contains_roadmap
14. test_report_contains_risks
15. test_report_contains_traceability
16. test_missing_optional_fields_do_not_crash
17. test_empty_recommendations_do_not_crash
18. test_no_fabricated_evidence
19. test_backward_compatible_roadmap_list
20. test_pdf_endpoint
21. test_docx_endpoint
22. test_safe_filename
23. test_content_disposition
24. test_pdf_content_type
25. test_docx_content_type
"""

import io
import pytest
import docx
from unittest.mock import AsyncMock, patch

from app.services.report_service import report_service, ReportService
from app.schemas.report import NormalizedReport


# ============================================================
# TEST FIXTURES & SAMPLE DATA
# ============================================================

@pytest.fixture
def sample_analysis_payload():
    return {
        "project_id": "proj_test_777",
        "title": "Plant Leaf Disease Detection",
        "domain": "Computer Vision",
        "detected_domain": "Computer Vision",
        "domain_source": "Automated Taxonomy",
        "description": "Build a computer vision system to detect plant diseases from leaf images.",
        "analysis": {
            "project_title": "Plant Leaf Disease Detection",
            "domain": "Computer Vision",
            "feasibility_score": 88,
            "project_summary": "Deep learning system for early agricultural blight identification.",
            "innovation_highlights": ["Self-supervised leaf attention", "Lightweight edge deployment"],
            "final_recommendation": "High academic and practical feasibility. Proceed with transfer learning.",
            "risk_analysis": ["Lighting variability in outdoor field conditions"]
        },
        "papers": [
            {
                "id": "openalex_w12345",
                "title": "Deep Learning for Plant Disease Detection: A Survey",
                "authors": "Smith et al.",
                "year": "2023",
                "domain": "Computer Vision",
                "url": "https://openalex.org/w12345",
                "summary": "Benchmarking CNN and Vision Transformer architectures on crop datasets."
            }
        ],
        "datasets": [
            {
                "id": "ds_leaf_99",
                "name": "PlantVillage Benchmark Dataset",
                "domain": "Computer Vision",
                "task": "Image Classification",
                "source": "https://example.org/plantvillage",
                "description": "54,306 images of healthy and diseased plant leaves across 38 classes."
            }
        ],
        "algorithms": [
            {
                "id": "algo_resnet50",
                "name": "ResNet-50",
                "category": "Deep Learning",
                "complexity": "Medium",
                "problem_types": "Image Classification",
                "source": "knowledge_base"
            }
        ],
        "technologies": [
            {
                "name": "PyTorch",
                "category": "Deep Learning Framework",
                "purpose": "Model training and inference",
                "reason": "De-facto ecosystem standard for computer vision.",
                "relationship_to_algorithm": "Implements ResNet layers.",
                "source": "implementation_reasoning"
            },
            {
                "name": "FastAPI",
                "category": "API Framework",
                "purpose": "Inference endpoint",
                "reason": "Asynchronous REST endpoint handling.",
                "source": "implementation_reasoning"
            }
        ],
        "complexity": {
            "score": 60.2,
            "level": "High",
            "estimated_effort": {
                "min_hours": 120,
                "max_hours": 220,
                "unit": "hours",
                "estimated_weeks": "7-11 weeks (part-time, ~15-20 hrs/week)"
            },
            "factors": [
                {
                    "factor": "Algorithm Complexity",
                    "score": 83.0,
                    "weight": 0.25,
                    "reason": "Convolutional feature extraction adds training overhead."
                },
                {
                    "factor": "Data Complexity",
                    "score": 70.0,
                    "weight": 0.20,
                    "reason": "Image dataset requires spatial resizing and augmentations."
                }
            ],
            "key_challenges": ["Outdoor lighting variability", "Class imbalance in blight categories"],
            "assumptions": ["GPU acceleration available", "Dataset available in RGB format"],
            "limitations": ["Inference latency on ultra-low-power edge devices is unknown"]
        },
        "roadmap": {
            "project_title": "Plant Leaf Disease Detection",
            "project_goal": "Deliver a validated Computer Vision solution for plant disease detection.",
            "domain": "Computer Vision",
            "total_estimated_duration": "7-11 weeks (part-time, ~15-20 hrs/week)",
            "total_estimated_hours": {"min": 120, "max": 220},
            "source": "deterministic_fallback",
            "phases": [
                {
                    "phase_id": "phase_1",
                    "phase": 1,
                    "name": "Problem Formulation & Literature Review",
                    "objective": "Establish research baselines and benchmark targets.",
                    "duration": "Weeks 1-2 (20-35 hours)",
                    "duration_hours": {"min": 20, "max": 35},
                    "tasks": ["Review OpenAlex papers", "Set up Git environment"],
                    "deliverables": ["Project charter", "Literature summary"],
                    "dependencies": [],
                    "validation": ["Stakeholder metric sign-off"],
                    "milestone": "M1: Project Charter Established"
                },
                {
                    "phase_id": "phase_2",
                    "phase": 2,
                    "name": "Image Ingestion & Augmentation",
                    "objective": "Clean and augment leaf photographs.",
                    "duration": "Weeks 3-5 (35-60 hours)",
                    "duration_hours": {"min": 35, "max": 60},
                    "tasks": ["Download PlantVillage", "Apply Albumentations transforms"],
                    "deliverables": ["Normalized image dataset"],
                    "dependencies": ["phase_1"],
                    "validation": ["Class balance verification"],
                    "milestone": "M2: Data Pipeline Validated"
                }
            ],
            "milestones": [
                {"milestone_id": "m1", "name": "Charter Established", "target_phase": "phase_1", "criteria": "Sign-off"}
            ],
            "deliverables": ["Project charter", "Literature summary", "Normalized image dataset"],
            "dependencies": [{"from_phase": "phase_1", "to_phase": "phase_2", "reason": "Data needs problem scope."}],
            "validation_strategy": ["Test split isolation", "Cross-entropy loss convergence"],
            "risks": [
                {"risk": "Class imbalance in rare disease classes", "phase": "phase_2", "mitigation": "Apply SMOTE or weighted loss"}
            ],
            "evidence": {
                "domain": "Computer Vision",
                "papers": ["openalex_w12345"],
                "datasets": ["ds_leaf_99"],
                "algorithms": ["algo_resnet50"],
                "similar_projects": ["project_001"],
                "complexity_score": 60.2,
                "complexity_level": "High"
            }
        }
    }


# ============================================================
# UNIT TESTS: NORMALIZATION
# ============================================================

def test_normalize_analysis(sample_analysis_payload):
    """1. Test that raw analysis data normalizes cleanly into NormalizedReport."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert isinstance(report, NormalizedReport)
    assert report.project_overview.title == "Plant Leaf Disease Detection"
    assert report.project_overview.domain == "Computer Vision"
    assert len(report.papers) == 1
    assert len(report.datasets) == 1
    assert len(report.algorithms) == 1
    assert len(report.technologies) == 2
    assert report.complexity.score == 60.2
    assert len(report.roadmap.phases) == 2


# ============================================================
# PDF GENERATION & VALIDATION TESTS
# ============================================================

def test_pdf_generation(sample_analysis_payload):
    """2. Test that PDF generation produces non-empty bytes."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    pdf_bytes = report_service.generate_pdf(report)
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 0


def test_pdf_is_valid(sample_analysis_payload):
    """4. Test that PDF output has valid PDF header signature and structure."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    pdf_bytes = report_service.generate_pdf(report)

    # Standard PDF magic header
    assert pdf_bytes.startswith(b"%PDF-")
    # File must be substantial (> 2 KB)
    assert len(pdf_bytes) > 2000
    # Must contain EOF marker somewhere near end
    assert b"%%EOF" in pdf_bytes[-1024:]


# ============================================================
# DOCX GENERATION & VALIDATION TESTS
# ============================================================

def test_docx_generation(sample_analysis_payload):
    """3. Test that DOCX generation produces non-empty bytes."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    docx_bytes = report_service.generate_docx(report)
    assert isinstance(docx_bytes, bytes)
    assert len(docx_bytes) > 0


def test_docx_is_valid(sample_analysis_payload):
    """5. Test that DOCX output has valid ZIP magic bytes and reopens with python-docx."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    docx_bytes = report_service.generate_docx(report)

    # DOCX files are zip archives starting with PK\x03\x04
    assert docx_bytes.startswith(b"PK\x03\x04")
    assert len(docx_bytes) > 2000

    # Must reopen cleanly in python-docx
    doc = docx.Document(io.BytesIO(docx_bytes))
    full_text = "\n".join([p.text for p in doc.paragraphs])
    assert "Plant Leaf Disease Detection" in full_text
    assert "Computer Vision" in full_text


# ============================================================
# CONTENT & FIELD INCLUSION TESTS
# ============================================================

def test_report_contains_project_title(sample_analysis_payload):
    """6. Title is correctly captured in normalized report."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert report.project_overview.title == "Plant Leaf Disease Detection"
    assert "Plant Leaf Disease Detection" in report.metadata.title


def test_report_contains_domain(sample_analysis_payload):
    """7. Domain is correctly captured in normalized report."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert report.project_overview.domain == "Computer Vision"
    assert report.traceability.domain == "Computer Vision"


def test_report_contains_papers(sample_analysis_payload):
    """8. Papers are present and contain actual title and URL."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert len(report.papers) == 1
    p = report.papers[0]
    assert p.paper_id == "openalex_w12345"
    assert "Deep Learning for Plant Disease Detection" in p.title
    assert p.url == "https://openalex.org/w12345"


def test_report_contains_datasets(sample_analysis_payload):
    """9. Datasets are present and contain actual name and description."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert len(report.datasets) == 1
    d = report.datasets[0]
    assert d.dataset_id == "ds_leaf_99"
    assert "PlantVillage" in d.name


def test_report_contains_algorithms(sample_analysis_payload):
    """10. Algorithms distinguish knowledge_base vs reasoning."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert len(report.algorithms) == 1
    a = report.algorithms[0]
    assert a.name == "ResNet-50"
    assert a.source == "knowledge_base"


def test_report_contains_technologies(sample_analysis_payload):
    """11. Technologies are present with roles and categories."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert len(report.technologies) == 2
    tech_names = [t.name for t in report.technologies]
    assert "PyTorch" in tech_names
    assert "FastAPI" in tech_names


def test_report_contains_complexity(sample_analysis_payload):
    """12. Complexity score, level, and factors are accurately captured."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert report.complexity.score == 60.2
    assert report.complexity.level == "High"
    assert report.complexity.effort_min_hours == 120
    assert report.complexity.effort_max_hours == 220
    assert len(report.complexity.factors) == 2


def test_report_contains_roadmap(sample_analysis_payload):
    """13. Roadmap phases, milestones, deliverables are present."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert len(report.roadmap.phases) == 2
    assert report.roadmap.phases[0].name == "Problem Formulation & Literature Review"
    assert len(report.roadmap.phases[0].tasks) >= 2


def test_report_contains_risks(sample_analysis_payload):
    """14. Risks and actionable mitigations are present."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    assert len(report.risks) >= 1
    assert "imbalance" in report.risks[0].risk.lower()
    assert report.risks[0].mitigation != ""


def test_report_contains_traceability(sample_analysis_payload):
    """15. Traceability contains genuine knowledge-base IDs."""
    report = report_service.normalize_project_analysis(sample_analysis_payload)
    t = report.traceability
    assert "openalex_w12345" in t.paper_ids
    assert "ds_leaf_99" in t.dataset_ids
    assert "algo_resnet50" in t.algorithm_ids
    assert "project_001" in t.similar_project_ids


# ============================================================
# ROBUSTNESS & EDGE CASE TESTS
# ============================================================

def test_missing_optional_fields_do_not_crash():
    """16. Minimal empty payload normalizes and renders without crashing."""
    minimal_payload = {
        "title": "Minimal System",
        "domain": "General AI"
    }
    report = report_service.normalize_project_analysis(minimal_payload)
    assert report.project_overview.title == "Minimal System"

    pdf_bytes = report_service.generate_pdf(report)
    assert len(pdf_bytes) > 1000

    docx_bytes = report_service.generate_docx(report)
    assert len(docx_bytes) > 1000


def test_empty_recommendations_do_not_crash():
    """17. Empty lists for papers, datasets, algorithms do not crash generator."""
    empty_recs_payload = {
        "title": "Zero Recs Project",
        "domain": "General AI",
        "description": "Nothing retrieved.",
        "papers": [],
        "datasets": [],
        "algorithms": [],
        "technologies": []
    }
    report = report_service.normalize_project_analysis(empty_recs_payload)
    pdf_bytes = report_service.generate_pdf(report)
    docx_bytes = report_service.generate_docx(report)
    assert len(pdf_bytes) > 1000
    assert len(docx_bytes) > 1000


def test_no_fabricated_evidence():
    """18. When no evidence exists, empty lists are preserved without inventing IDs."""
    raw = {
        "title": "Empty Evidence Project",
        "domain": "General AI",
        "roadmap": {}
    }
    report = report_service.normalize_project_analysis(raw)
    assert report.traceability.paper_ids == []
    assert report.traceability.dataset_ids == []
    assert report.traceability.algorithm_ids == []


def test_backward_compatible_roadmap_list():
    """19. Older roadmap phase list format is properly normalized."""
    old_roadmap_payload = {
        "title": "Old Format Project",
        "domain": "Computer Vision",
        "roadmap": [
            {
                "phase": 1,
                "title": "Data Gathering",
                "duration": "Weeks 1-3",
                "goals": ["Collect initial images"],
                "deliverables": ["Dataset disk"]
            },
            {
                "phase": 2,
                "title": "Model Training",
                "duration": "Weeks 4-6",
                "goals": ["Train model"],
                "deliverables": ["Model checkpoint"]
            }
        ]
    }
    report = report_service.normalize_project_analysis(old_roadmap_payload)
    assert len(report.roadmap.phases) == 2
    assert report.roadmap.phases[0].name == "Data Gathering"
    assert report.roadmap.phases[1].name == "Model Training"


def test_safe_filename():
    """22. Safe filename sanitizes malicious path traversal strings."""
    malicious_title = "../../../etc/passwd!@#$ Plant Leaf Disease %^&*() Detection"
    fname_pdf = report_service.generate_safe_filename(malicious_title, "proj_01", "pdf")
    fname_docx = report_service.generate_safe_filename(malicious_title, "proj_01", "docx")

    assert ".." not in fname_pdf
    assert "/" not in fname_pdf
    assert "\\" not in fname_pdf
    assert fname_pdf.endswith(".pdf")
    assert fname_pdf.startswith("ai_mentor_report_")

    assert ".." not in fname_docx
    assert "/" not in fname_docx
    assert "\\" not in fname_docx
    assert fname_docx.endswith(".docx")


# ============================================================
# API ENDPOINT INTEGRATION TESTS
# ============================================================

@pytest.mark.asyncio
async def test_pdf_endpoint(async_client, sample_analysis_payload):
    """20, 23 & 24. Test POST /api/v1/project/report/pdf endpoint, Content-Type & Content-Disposition."""
    resp = await async_client.post(
        "/api/v1/project/report/pdf",
        json={"project_data": sample_analysis_payload}
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert "attachment" in resp.headers["content-disposition"]
    assert "ai_mentor_report_plant_leaf_disease_detection" in resp.headers["content-disposition"]
    assert resp.content.startswith(b"%PDF-")


@pytest.mark.asyncio
async def test_docx_endpoint(async_client, sample_analysis_payload):
    """21, 23 & 25. Test POST /api/v1/project/report/docx endpoint, Content-Type & Content-Disposition."""
    resp = await async_client.post(
        "/api/v1/project/report/docx",
        json={"project_data": sample_analysis_payload}
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    assert "attachment" in resp.headers["content-disposition"]
    assert resp.content.startswith(b"PK\x03\x04")


@pytest.mark.asyncio
async def test_report_endpoint_by_stored_project_id(async_client, sample_analysis_payload):
    """Test report generation by retrieving project via stored project_id."""
    from app.services.project_service import _in_memory_projects
    _in_memory_projects.append(sample_analysis_payload)

    resp = await async_client.post(
        "/api/v1/project/report/pdf",
        json={"project_id": "proj_test_777"}
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert resp.content.startswith(b"%PDF-")


@pytest.mark.asyncio
async def test_report_endpoint_missing_parameters(async_client):
    """Test 400 error when neither project_id nor project_data is provided."""
    resp = await async_client.post(
        "/api/v1/project/report/pdf",
        json={}
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_report_endpoint_nonexistent_project_id(async_client):
    """Test 404 error when project_id does not exist."""
    resp = await async_client.post(
        "/api/v1/project/report/pdf",
        json={"project_id": "nonexistent_proj_99999"}
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_content_disposition(async_client, sample_analysis_payload):
    """23. Test Content-Disposition header formatting."""
    resp_pdf = await async_client.post(
        "/api/v1/project/report/pdf",
        json={"project_data": sample_analysis_payload}
    )
    assert "Content-Disposition" in resp_pdf.headers
    assert resp_pdf.headers["Content-Disposition"].startswith("attachment; filename=")

    resp_docx = await async_client.post(
        "/api/v1/project/report/docx",
        json={"project_data": sample_analysis_payload}
    )
    assert "Content-Disposition" in resp_docx.headers
    assert resp_docx.headers["Content-Disposition"].startswith("attachment; filename=")


@pytest.mark.asyncio
async def test_pdf_content_type(async_client, sample_analysis_payload):
    """24. Test PDF Content-Type is application/pdf."""
    resp = await async_client.post(
        "/api/v1/project/report/pdf",
        json={"project_data": sample_analysis_payload}
    )
    assert resp.headers["content-type"] == "application/pdf"


@pytest.mark.asyncio
async def test_docx_content_type(async_client, sample_analysis_payload):
    """25. Test DOCX Content-Type is application/vnd.openxmlformats-officedocument.wordprocessingml.document."""
    resp = await async_client.post(
        "/api/v1/project/report/docx",
        json={"project_data": sample_analysis_payload}
    )
    assert resp.headers["content-type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

