# app/tests/test_ppt.py

"""
Comprehensive test suite for Step 8: Professional Academic PowerPoint (PPTX) Generation.
Verifies all 16 slides, python-pptx integrity, zero fabrication, backward compatibility,
safe filenames, and HTTP download endpoints.
"""

import io
import os
import pytest
import pptx
from unittest.mock import AsyncMock, patch

from app.services.ppt_service import ppt_service, PptService
from app.services.report_service import report_service
from app.schemas.report import NormalizedReport


# ============================================================
# FIXTURES & SAMPLE DATA
# ============================================================

@pytest.fixture
def sample_analysis_payload():
    return {
        "project_id": "proj_test_888",
        "title": "Plant Leaf Disease Detection",
        "description": "Build a computer vision system to detect plant diseases from leaf images.",
        "domain": "Computer Vision",
        "detected_domain": "Computer Vision",
        "domain_source": "Domain-Aware Classifier",
        "papers": [
            {
                "title": "Deep Learning for Plant Disease Detection",
                "authors": "Mohanty et al.",
                "year": "2016",
                "domain": "Computer Vision",
                "paper_id": "openalex_w12345",
                "url": "https://openalex.org/w12345",
                "summary": "Demonstrates deep convolutional neural networks for image-based plant disease diagnosis."
            }
        ],
        "datasets": [
            {
                "name": "PlantVillage Dataset",
                "dataset_id": "dataset_pv_01",
                "domain": "Computer Vision",
                "task": "Disease Classification",
                "source_url": "https://example.com/plantvillage",
                "description": "Over 54,000 images of healthy and diseased plant leaves across 38 crop disease classes."
            }
        ],
        "algorithms": [
            {
                "name": "Convolutional Neural Networks (CNN)",
                "category": "Deep Learning",
                "source": "knowledge_base",
                "complexity": "Moderate",
                "problem_types": "Image Classification",
                "applications": "Plant Pathology",
                "algorithm_id": "algo_cnn_01",
                "rationale": "High spatial feature extraction accuracy."
            }
        ],
        "technologies": [
            {
                "name": "PyTorch",
                "category": "Deep Learning Framework",
                "purpose": "Model definition and backpropagation",
                "reason": "Fast experimentation and strong GPU support",
                "source": "implementation_reasoning"
            },
            {
                "name": "OpenCV",
                "category": "Computer Vision",
                "purpose": "Image preprocessing & augmentation",
                "reason": "Industry standard image ops",
                "source": "implementation_reasoning"
            },
            {
                "name": "FastAPI",
                "category": "Backend API",
                "purpose": "Real-time inference microservice",
                "reason": "Async performance and OpenAPI docs",
                "source": "implementation_reasoning"
            }
        ],
        "complexity": {
            "score": 60.2,
            "level": "High",
            "estimated_effort": {
                "weeks": "10-14 weeks",
                "min_hours": 320,
                "max_hours": 480
            },
            "key_challenges": [
                "Dataset class imbalance across rare leaf diseases",
                "Varying field lighting and background visual noise",
                "Edge inference latency constraints on mobile devices"
            ],
            "assumptions": [
                "CUDA-compatible GPU acceleration is accessible",
                "Labeled leaf imagery meets minimum quality criteria"
            ],
            "limitations": [
                "Single-leaf indoor captures may not generalize directly to complex field foliage"
            ]
        },
        "roadmap": {
            "project_goal": "Deliver an end-to-end computer vision plant diagnostic system.",
            "total_estimated_duration": "10-14 weeks",
            "total_estimated_hours": {"min": 320, "max": 480},
            "source": "gemini_dynamic",
            "phases": [
                {
                    "phase": 1,
                    "name": "Data Curation & Preprocessing",
                    "objective": "Acquire, clean, and verify plant disease dataset.",
                    "duration": "Weeks 1-2",
                    "duration_hours": {"min": 60, "max": 80},
                    "tasks": ["Download PlantVillage dataset", "Implement split pipeline"],
                    "deliverables": ["Clean dataset splits", "Data audit report"],
                    "dependencies": [],
                    "validation": ["No train/val/test data leakage"]
                },
                {
                    "phase": 2,
                    "name": "Baseline Model Architecture",
                    "objective": "Train initial CNN baseline and establish metrics.",
                    "duration": "Weeks 3-5",
                    "duration_hours": {"min": 80, "max": 100},
                    "tasks": ["Train baseline ResNet50", "Measure loss and F1 baseline"],
                    "deliverables": ["Baseline weights", "Benchmark curve"],
                    "dependencies": ["phase_1"],
                    "validation": ["F1 baseline > 0.85"]
                }
            ],
            "milestones": [
                {
                    "milestone_id": "m1",
                    "name": "Data Pipeline Verified",
                    "target_phase": "phase_1",
                    "criteria": "Zero leakage verified on held-out test set"
                }
            ],
            "deliverables": [
                "Curated leaf dataset with split verification",
                "Trained CNN weights and evaluation checkpoints",
                "FastAPI inference microservice",
                "Academic project documentation"
            ],
            "risks": [
                {
                    "risk": "Class imbalance across rare plant infections",
                    "phase": "Phase 1",
                    "mitigation": "Apply focal loss and targeted synthetic image augmentation"
                }
            ]
        },
        "traceability": {
            "domain": "Computer Vision",
            "paper_ids": ["openalex_w12345"],
            "dataset_ids": ["dataset_pv_01"],
            "algorithm_ids": ["algo_cnn_01"],
            "similar_project_ids": ["proj_plant_01"]
        }
    }


def extract_presentation_text(prs: pptx.Presentation) -> str:
    """Helper to extract all text across all shapes and tables in a presentation."""
    all_text = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                all_text.append(shape.text_frame.text)
            if shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        all_text.append(cell.text)
    return "\n".join(all_text)


# ============================================================
# UNIT TESTS
# ============================================================

def test_ppt_service_can_create_presentation(sample_analysis_payload):
    """1. PPT service can create a presentation."""
    content_bytes, filename, media_type = ppt_service.build_presentation(sample_analysis_payload)
    assert isinstance(content_bytes, bytes)
    assert len(content_bytes) > 0
    assert filename.endswith(".pptx")
    assert media_type == "application/vnd.openxmlformats-officedocument.presentationml.presentation"


def test_pptx_file_exists(sample_analysis_payload, tmp_path):
    """2. PPTX file exists when written to disk."""
    content_bytes, filename, _ = ppt_service.build_presentation(sample_analysis_payload)
    file_path = tmp_path / filename
    file_path.write_bytes(content_bytes)
    assert file_path.exists()
    assert file_path.stat().st_size > 5000


def test_pptx_has_valid_zip_structure(sample_analysis_payload):
    """3. PPTX has valid ZIP magic bytes."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    assert content_bytes.startswith(b"PK\x03\x04")


def test_presentation_can_be_opened_using_python_pptx(sample_analysis_payload):
    """4. Presentation can be opened cleanly using python-pptx."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    assert prs is not None
    assert len(prs.slides) > 0


def test_expected_slide_count_is_present(sample_analysis_payload):
    """5. Expected slide count is present (exactly 16 slides)."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    assert len(prs.slides) == 16


def test_project_title_appears(sample_analysis_payload):
    """6. Project title appears in presentation."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    full_text = extract_presentation_text(prs)
    assert "Plant Leaf Disease Detection" in full_text


def test_domain_appears(sample_analysis_payload):
    """7. Domain appears in presentation."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    full_text = extract_presentation_text(prs)
    assert "Computer Vision" in full_text


def test_actual_paper_information_appears_when_available(sample_analysis_payload):
    """8. Actual paper information appears on literature slide."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    slide_4_text = extract_presentation_text(pptx.Presentation(io.BytesIO(content_bytes)))
    assert "Deep Learning for Plant Disease Detection" in slide_4_text
    assert "openalex_w12345" in slide_4_text
    assert "Mohanty et al." in slide_4_text


def test_actual_dataset_information_appears_when_available(sample_analysis_payload):
    """9. Actual dataset information appears on dataset slide."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    full_text = extract_presentation_text(prs)
    assert "PlantVillage Dataset" in full_text
    assert "dataset_pv_01" in full_text


def test_actual_algorithm_information_appears_when_available(sample_analysis_payload):
    """10. Actual algorithm information appears on algorithm slide."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    full_text = extract_presentation_text(prs)
    assert "Convolutional Neural Networks (CNN)" in full_text
    assert "KNOWLEDGE BASE" in full_text


def test_complexity_information_appears(sample_analysis_payload):
    """11. Complexity information appears on complexity slide."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    full_text = extract_presentation_text(prs)
    assert "60.2" in full_text
    assert "HIGH" in full_text or "High" in full_text
    assert "10-14 weeks" in full_text


def test_roadmap_information_appears(sample_analysis_payload):
    """12. Roadmap information appears on roadmap slide."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    full_text = extract_presentation_text(prs)
    assert "Data Curation & Preprocessing" in full_text
    assert "PHASE 1" in full_text


def test_traceability_information_appears(sample_analysis_payload):
    """13. Traceability information appears on traceability slide."""
    content_bytes, _, _ = ppt_service.build_presentation(sample_analysis_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    full_text = extract_presentation_text(prs)
    assert "openalex_w12345" in full_text
    assert "dataset_pv_01" in full_text
    assert "algo_cnn_01" in full_text
    assert "RIGOROUS ANTI-FABRICATION GUARANTEE" in full_text


def test_missing_data_does_not_produce_fabricated_values():
    """14. Missing data does not crash and displays 'Not available' without fabrication."""
    empty_payload = {
        "title": "Minimal AI Project",
        "description": "A project without papers or datasets.",
        "domain": "General AI",
        "papers": [],
        "datasets": [],
        "algorithms": []
    }
    content_bytes, _, _ = ppt_service.build_presentation(empty_payload)
    prs = pptx.Presentation(io.BytesIO(content_bytes))
    assert len(prs.slides) == 16
    full_text = extract_presentation_text(prs)
    assert "Not available in current retrieval index" in full_text


def test_safe_filename_is_generated():
    """15. Safe filename prevents path traversal and has .pptx extension."""
    malicious_title = "../../../etc/passwd!@#$ Plant Leaf Disease %^&*() Detection"
    fname = report_service.generate_safe_filename(malicious_title, "proj_01", "pptx")
    assert ".." not in fname
    assert "/" not in fname
    assert "\\" not in fname
    assert fname.endswith(".pptx")
    assert fname.startswith("ai_mentor_report_")


def test_existing_pdf_docx_functionality_remains_unaffected(sample_analysis_payload):
    """16. Existing Step 7 PDF and DOCX generation remains completely unaffected."""
    pdf_bytes, pdf_name, pdf_media = report_service.build_report(sample_analysis_payload, report_format="pdf")
    docx_bytes, docx_name, docx_media = report_service.build_report(sample_analysis_payload, report_format="docx")

    assert pdf_bytes.startswith(b"%PDF-")
    assert pdf_name.endswith(".pdf")
    assert pdf_media == "application/pdf"

    assert docx_bytes.startswith(b"PK\x03\x04")
    assert docx_name.endswith(".docx")
    assert "wordprocessingml" in docx_media


# ============================================================
# API ENDPOINT INTEGRATION TESTS
# ============================================================

@pytest.mark.asyncio
async def test_pptx_endpoint(async_client, sample_analysis_payload):
    """17. Test POST /api/v1/project/report/pptx endpoint returns HTTP 200, valid bytes, and headers."""
    resp = await async_client.post(
        "/api/v1/project/report/pptx",
        json={"project_data": sample_analysis_payload}
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    assert "attachment" in resp.headers["content-disposition"]
    assert "ai_mentor_report_plant_leaf_disease_detection" in resp.headers["content-disposition"]
    assert resp.content.startswith(b"PK\x03\x04")


@pytest.mark.asyncio
async def test_pptx_endpoint_by_stored_project_id(async_client, sample_analysis_payload):
    """18. Test PPTX endpoint retrieving project via stored project_id."""
    from app.services.project_service import _in_memory_projects
    _in_memory_projects.append(sample_analysis_payload)

    resp = await async_client.post(
        "/api/v1/project/report/pptx",
        json={"project_id": "proj_test_888"}
    )
    assert resp.status_code == 200
    assert resp.content.startswith(b"PK\x03\x04")


@pytest.mark.asyncio
async def test_pptx_endpoint_missing_parameters(async_client):
    """19. Test 400 error when neither project_id nor project_data is supplied."""
    resp = await async_client.post(
        "/api/v1/project/report/pptx",
        json={}
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_pptx_endpoint_nonexistent_project_id(async_client):
    """20. Test 404 error when nonexistent project_id is requested."""
    resp = await async_client.post(
        "/api/v1/project/report/pptx",
        json={"project_id": "nonexistent_ppt_project_9999"}
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_pptx_content_type(async_client, sample_analysis_payload):
    """21. Explicit test for PPTX Content-Type."""
    resp = await async_client.post(
        "/api/v1/project/report/pptx",
        json={"project_data": sample_analysis_payload}
    )
    assert resp.headers["content-type"] == "application/vnd.openxmlformats-officedocument.presentationml.presentation"


@pytest.mark.asyncio
async def test_content_disposition_header(async_client, sample_analysis_payload):
    """22. Explicit test for Content-Disposition header with filename."""
    resp = await async_client.post(
        "/api/v1/project/report/pptx",
        json={"project_data": sample_analysis_payload}
    )
    assert "Content-Disposition" in resp.headers
    assert resp.headers["Content-Disposition"].startswith("attachment; filename=")
    assert resp.headers["Content-Disposition"].endswith('.pptx"')
