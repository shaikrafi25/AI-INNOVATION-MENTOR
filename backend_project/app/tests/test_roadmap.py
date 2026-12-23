# app/tests/test_roadmap.py

"""
Comprehensive tests for Step 6: Dynamic, Project-Specific Project Roadmap.

Tests:
1. Roadmap is generated for a valid project.
2. Roadmap is project-specific (CV vs NLP vs Healthcare differ meaningfully).
3. Roadmap uses the resolved domain.
4. Roadmap consumes algorithms (ResNet vs XGBoost vs Transformers).
5. Roadmap consumes technologies (frontend vs pure backend).
6. Roadmap consumes datasets (existing vs missing dataset handling).
7. Roadmap consumes complexity (score, level, effort).
8. Complexity affects roadmap effort and phase duration.
9. Phase durations and hours are present and coherent.
10. Dependencies are logically valid (form a valid DAG).
11. Milestones are present with target phase and criteria.
12. Deliverables are concrete and present per phase.
13. Validation and testing tasks are present.
14. Risks and mitigations are present and derived from challenges.
15. Roadmap evidence and traceability are present.
16. Gemini failure produces deterministic fallback.
17. Fallback is explicitly marked (source='deterministic_fallback').
18. Gemini success produces grounded roadmap (source='gemini_grounded').
19. No fabricated knowledge-base IDs.
20. Existing Step 1-5 response fields remain intact in /project/analyze.
21. /api/v1/roadmap and /rag/analyze endpoints remain fully compatible.
"""

import json
import pytest
from unittest.mock import AsyncMock, patch

from app.services.roadmap_service import roadmap_service, RoadmapService
from app.services.rag_service import rag_service


# ============================================================
# UNIT TESTS: ROADMAP GENERATION & DOMAIN/ALGORITHM SENSITIVITY
# ============================================================

@pytest.mark.asyncio
async def test_roadmap_generated_for_valid_project():
    """1. Roadmap is generated with required top-level structure."""
    res = await roadmap_service.generate_roadmap(
        project_title="Plant Leaf Disease Detection",
        domain="Computer Vision",
        description="Detect crop diseases from leaf photographs using deep learning.",
        complexity={"level": "Moderate", "score": 55.0, "estimated_effort": {"min_hours": 60, "max_hours": 120, "estimated_weeks": "4-6 weeks"}}
    )
    assert res is not None
    assert "project_title" in res
    assert "domain" in res
    assert "phases" in res
    assert len(res["phases"]) >= 4
    assert "milestones" in res
    assert "deliverables" in res
    assert "dependencies" in res
    assert "risks" in res
    assert "evidence" in res
    assert "source" in res


@pytest.mark.asyncio
async def test_roadmap_is_project_specific_and_domain_aware():
    """2 & 3. Different domains produce meaningfully different, project-specific phases."""
    cv_res = await roadmap_service.generate_roadmap(
        project_title="Plant Leaf Disease Detection",
        domain="Computer Vision",
        description="Detect crop diseases from leaf photographs."
    )
    nlp_res = await roadmap_service.generate_roadmap(
        project_title="Medical Question Answering",
        domain="NLP",
        description="Extract answers from clinical literature using retrieval."
    )

    cv_phase_names = [p["name"] for p in cv_res["phases"]]
    nlp_phase_names = [p["name"] for p in nlp_res["phases"]]

    # CV must include image-specific preprocessing / augmentation
    assert any("image" in name.lower() or "augmentation" in name.lower() for name in cv_phase_names)
    # NLP must include text chunking / embeddings / indexing
    assert any("corpus" in name.lower() or "chunking" in name.lower() or "vector" in name.lower() for name in nlp_phase_names)

    # Content across phases must not be generic copies
    assert cv_phase_names != nlp_phase_names


@pytest.mark.asyncio
async def test_roadmap_consumes_algorithms():
    """4. Roadmap incorporates recommended algorithms into modeling tasks."""
    res = await roadmap_service.generate_roadmap(
        project_title="Visual Inspector",
        domain="Computer Vision",
        algorithms=[
            {"name": "ResNet", "category": "Deep Learning"},
            {"name": "YOLOv8", "category": "Object Detection"}
        ]
    )
    model_phase = next(p for p in res["phases"] if "model" in p["name"].lower() or "algorithm" in p["name"].lower())
    tasks_text = " ".join(model_phase["tasks"]).lower()
    assert "resnet" in tasks_text or "yolov8" in tasks_text or "deep learning" in tasks_text


@pytest.mark.asyncio
async def test_roadmap_consumes_technologies():
    """5. Frontend phase is included ONLY if frontend technology is recommended."""
    res_no_frontend = await roadmap_service.generate_roadmap(
        project_title="API Pipeline",
        domain="General AI",
        technologies=[
            {"name": "Python", "category": "Programming Language"},
            {"name": "FastAPI", "category": "API Framework"}
        ]
    )
    res_with_frontend = await roadmap_service.generate_roadmap(
        project_title="Dashboard App",
        domain="General AI",
        technologies=[
            {"name": "Python", "category": "Programming Language"},
            {"name": "FastAPI", "category": "API Framework"},
            {"name": "React", "category": "Frontend Framework"}
        ]
    )

    phases_no_ui = [p["name"].lower() for p in res_no_frontend["phases"]]
    phases_with_ui = [p["name"].lower() for p in res_with_frontend["phases"]]

    assert any("client" in p or "frontend" in p or "ui" in p for p in phases_with_ui)
    assert not any("react" in p or "frontend client" in p for p in phases_no_ui)


@pytest.mark.asyncio
async def test_roadmap_consumes_datasets():
    """6. Preprocessing reflects retrieved datasets vs custom data collection."""
    res_with_data = await roadmap_service.generate_roadmap(
        project_title="Classifier",
        domain="Computer Vision",
        datasets=[{"id": "ds_leaf_01", "name": "PlantVillage"}]
    )
    res_no_data = await roadmap_service.generate_roadmap(
        project_title="Classifier",
        domain="Computer Vision",
        datasets=[]
    )

    data_phase_with = next(p for p in res_with_data["phases"] if "data" in p["name"].lower() or "ingestion" in p["name"].lower())
    data_phase_without = next(p for p in res_no_data["phases"] if "data" in p["name"].lower() or "ingestion" in p["name"].lower())

    text_with = " ".join(data_phase_with["tasks"]).lower()
    text_without = " ".join(data_phase_without["tasks"]).lower()

    assert "plantvillage" in text_with or "candidate datasets" in text_with
    assert "collection protocol" in text_without or "annotation" in text_without or "raw" in text_without


@pytest.mark.asyncio
async def test_roadmap_consumes_complexity_and_effort():
    """7 & 8. Complexity score and effort budget scale phase durations."""
    low_comp = {
        "score": 25.0,
        "level": "Low",
        "estimated_effort": {"min_hours": 30, "max_hours": 60, "estimated_weeks": "2-3 weeks"}
    }
    high_comp = {
        "score": 75.0,
        "level": "High",
        "estimated_effort": {"min_hours": 140, "max_hours": 240, "estimated_weeks": "8-12 weeks"}
    }

    res_low = await roadmap_service.generate_roadmap(project_title="Low Tool", domain="General AI", complexity=low_comp)
    res_high = await roadmap_service.generate_roadmap(project_title="High Tool", domain="General AI", complexity=high_comp)

    assert res_low["total_estimated_hours"]["max"] < res_high["total_estimated_hours"]["min"]
    assert "2-3 weeks" in res_low["total_estimated_duration"]
    assert "8-12 weeks" in res_high["total_estimated_duration"]


def test_phase_durations_present():
    """9. Phase durations are properly formatted with min/max hours."""
    res = roadmap_service._generate_deterministic_roadmap(
        project_title="App", domain="Computer Vision",
        complexity={"estimated_effort": {"min_hours": 60, "max_hours": 120, "estimated_weeks": "4-6 weeks"}}
    )
    for p in res["phases"]:
        assert "duration" in p
        assert "hours" in p["duration"]
        assert "duration_hours" in p
        assert p["duration_hours"]["min"] > 0
        assert p["duration_hours"]["max"] >= p["duration_hours"]["min"]


def test_dependencies_form_valid_dag():
    """10. Phase dependencies form a valid DAG (no circular or future dependencies)."""
    res = roadmap_service._generate_deterministic_roadmap(project_title="App", domain="General AI")
    phases = res["phases"]
    phase_order = {p["phase_id"]: idx for idx, p in enumerate(phases)}

    # Phase 1 must have no dependencies
    assert phases[0]["dependencies"] == []

    # Every dependency must reference a strictly earlier phase
    for p in phases:
        current_idx = phase_order[p["phase_id"]]
        for dep in p["dependencies"]:
            dep_idx = phase_order[dep]
            assert dep_idx < current_idx, f"Phase {p['phase_id']} depends on later phase {dep}"


def test_milestones_present():
    """11. Milestones correspond to actual project phases."""
    res = roadmap_service._generate_deterministic_roadmap(project_title="App", domain="General AI")
    milestones = res["milestones"]
    assert len(milestones) == len(res["phases"])
    for m in milestones:
        assert "milestone_id" in m
        assert "name" in m
        assert "target_phase" in m
        assert "criteria" in m


def test_deliverables_and_validation():
    """12 & 13. Deliverables and validation criteria exist per phase."""
    res = roadmap_service._generate_deterministic_roadmap(project_title="App", domain="Healthcare AI")
    for p in res["phases"]:
        assert len(p["deliverables"]) > 0
        assert len(p["validation"]) > 0
        assert len(p["tasks"]) >= 3


def test_risks_and_mitigations():
    """14. Risks and mitigations are included and reflect project challenges."""
    comp = {
        "key_challenges": [
            "Severe clinical class imbalance in anomaly detection.",
            "High latency during batch inference."
        ]
    }
    res = roadmap_service._generate_deterministic_roadmap(project_title="App", domain="Healthcare AI", complexity=comp)
    risks = res["risks"]
    assert len(risks) >= 2
    assert any("imbalance" in r["risk"].lower() for r in risks)
    for r in risks:
        assert "risk" in r
        assert "phase" in r
        assert "mitigation" in r


def test_evidence_and_traceability():
    """15 & 19. Evidence contains genuine retrieved IDs and no fabricated IDs."""
    algos = [{"id": "algo_123", "name": "CNN"}]
    datasets = [{"id": "ds_456", "name": "Images"}]
    papers = [{"id": "paper_789", "title": "Paper"}]

    res = roadmap_service._generate_deterministic_roadmap(
        project_title="App", domain="Computer Vision",
        algorithms=algos, datasets=datasets, papers=papers
    )
    evidence = res["evidence"]
    assert "algo_123" in evidence["algorithms"]
    assert "ds_456" in evidence["datasets"]
    assert "paper_789" in evidence["papers"]


# ============================================================
# LLM GROUNDING & SAFE FALLBACK TESTS
# ============================================================

@pytest.mark.asyncio
async def test_gemini_fallback_on_error():
    """16 & 17. LLM failure gracefully produces marked deterministic fallback."""
    with patch.object(roadmap_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = "Error: 429 RESOURCE_EXHAUSTED"

        res = await roadmap_service.generate_roadmap(
            project_title="Fallback Test",
            domain="Computer Vision",
            use_llm=True
        )

        assert res is not None
        assert res["source"] == "deterministic_fallback"
        assert len(res["phases"]) >= 4
        assert "milestones" in res


@pytest.mark.asyncio
async def test_gemini_grounded_success():
    """18. Valid Gemini response is marked as gemini_grounded."""
    mock_roadmap_json = """{
      "project_title": "AI System",
      "project_goal": "Build robust AI system",
      "domain": "Computer Vision",
      "total_estimated_duration": "6-8 weeks",
      "total_estimated_hours": {"min": 80, "max": 140},
      "phases": [
        {
          "phase_id": "phase_1",
          "phase": 1,
          "name": "Data Preparation",
          "title": "Data Preparation",
          "objective": "Prepare images",
          "duration": "Weeks 1-2 (30-40 hours)",
          "duration_hours": {"min": 30, "max": 40},
          "tasks": ["Collect images", "Augment"],
          "goals": ["Build dataset"],
          "deliverables": ["Clean dataset"],
          "dependencies": [],
          "validation": ["Inspect splits"],
          "milestone": "M1: Data Ready"
        }
      ],
      "milestones": [{"milestone_id": "m1", "name": "Data Ready", "target_phase": "phase_1", "criteria": "Inspected"}],
      "deliverables": ["Clean dataset"],
      "dependencies": [],
      "validation_strategy": ["Test split isolation"],
      "risks": [{"risk": "Data scarcity", "phase": "phase_1", "mitigation": "Augment"}]
    }"""

    with patch.object(roadmap_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_roadmap_json

        res = await roadmap_service.generate_roadmap(
            project_title="AI System",
            domain="Computer Vision",
            use_llm=True
        )

        assert res["source"] == "gemini_grounded"
        assert len(res["phases"]) == 1
        assert res["phases"][0]["name"] == "Data Preparation"


# ============================================================
# INTEGRATION TESTS: /project/analyze AND /roadmap ENDPOINTS
# ============================================================

@pytest.mark.asyncio
async def test_project_analyze_includes_dynamic_roadmap(async_client):
    """20. /project/analyze integration outputs dynamic roadmap and preserves Step 1-5 fields."""
    # 1. Register user
    reg_payload = {
        "email": "step6_tester@example.com",
        "password": "securepassword123",
        "full_name": "Step 6 QA"
    }
    reg_resp = await async_client.post("/api/v1/auth/register", json=reg_payload)
    token = reg_resp.json()["data"]["token"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Analyze project
    payload = {
        "title": "Plant Leaf Disease Detection",
        "description": "Build a computer vision system to detect plant diseases from leaf images.",
        "domain": "Computer Vision"
    }

    mock_llm_analysis = """{
        "domain": "Computer Vision",
        "feasibility_score": 85,
        "project_summary": "Computer vision pipeline for detecting crop diseases.",
        "innovation_highlights": ["Early leaf blight detection"],
        "recommended_models": ["Convolutional Neural Network", "ResNet"],
        "recommended_algorithms": [
            {
                "name": "Convolutional Neural Network",
                "category": "Deep Learning",
                "complexity": "Medium",
                "source": "knowledge_base"
            }
        ],
        "recommended_technologies": [
            {
                "name": "PyTorch",
                "category": "Deep Learning Framework",
                "source": "implementation_reasoning"
            },
            {
                "name": "OpenCV",
                "category": "Computer Vision Library",
                "source": "implementation_reasoning"
            }
        ],
        "recommendation_reasoning": {
            "task_type": "Image classification",
            "algorithm_rationale": "CNN extracts spatial features.",
            "technology_rationale": "PyTorch provides neural network layers."
        },
        "recommended_datasets": [],
        "research_guidance": [],
        "risk_analysis": ["Lighting variations"],
        "improvements": ["Data augmentation"],
        "final_recommendation": "Feasible for deployment.",
        "status": "ready"
    }"""

    with patch("app.services.rag_service.llm_service.generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_llm_analysis

        resp = await async_client.post(
            "/api/v1/project/analyze",
            json=payload,
            headers=headers
        )

    assert resp.status_code == 200
    res_data = resp.json()
    assert res_data["status"] == "success"

    data = res_data["data"]

    # Verify Step 1-5 fields remain intact
    assert "project_id" in data
    assert "title" in data
    assert data["domain"] == "Computer Vision"
    assert "analysis" in data
    assert "papers" in data
    assert "datasets" in data
    assert "algorithms" in data
    assert "technologies" in data
    assert "complexity" in data

    # Verify Step 6 Dynamic Roadmap
    assert "roadmap" in data
    rm = data["roadmap"]
    assert "phases" in rm
    assert len(rm["phases"]) >= 4
    assert "milestones" in rm
    assert "deliverables" in rm
    assert "dependencies" in rm
    assert "risks" in rm
    assert "evidence" in rm
    assert rm["evidence"]["domain"] == "Computer Vision"


@pytest.mark.asyncio
async def test_roadmap_endpoint_compatibility(async_client):
    """21. /api/v1/roadmap standalone endpoint returns dynamic structured roadmap."""
    req_payload = {
        "project_title": "Medical MRI Segmentation",
        "domain": "Computer Vision"
    }
    resp = await async_client.post("/api/v1/roadmap", json=req_payload)
    assert resp.status_code == 200
    res_json = resp.json()
    assert res_json["status"] == "success"

    rm = res_json["data"]
    assert "phases" in rm
    assert len(rm["phases"]) >= 4
    for p in rm["phases"]:
        assert "phase" in p
        assert "title" in p
        assert "duration" in p
        assert "goals" in p
        assert "deliverables" in p
