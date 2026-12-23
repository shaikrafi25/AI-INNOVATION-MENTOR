# app/tests/test_complexity.py

"""
Comprehensive tests for Step 5: Explainable Project Complexity Estimation.

Tests:
1. Complexity score is always clamped between 0 and 100.
2. Complexity classification follows documented thresholds:
   - 0-30: Low
   - 31-60: Moderate
   - 61-80: High
   - 81-100: Very High
3. Deterministic scoring: same inputs produce exact identical output.
4. Algorithm complexity affects the score.
5. Dataset complexity affects the score.
6. Technology/integration complexity affects the score.
7. Deployment complexity affects the score.
8. Research complexity affects the score.
9. Similar-project evidence influences the estimate.
10. Missing information does not cause fabricated data.
11. Estimated effort is a practical range, not false precision.
12. Key challenges are returned and tailored to domain/algorithms.
13. Assumptions and limitations are structured under KNOWN, ESTIMATED, UNKNOWN.
14. Complexity output is included in /api/v1/project/analyze.
15. Existing Step 1-4 response fields remain intact.
"""

import pytest
from unittest.mock import AsyncMock, patch

from app.services.complexity_service import complexity_service, ComplexityService


# ============================================================
# UNIT TESTS: DETERMINISTIC SCORING & FACTOR BEHAVIOR
# ============================================================

def test_complexity_score_range():
    """1. Complexity score is always clamped between 0 and 100."""
    # Test extreme high factors
    extreme_high_factors = [
        {"factor": "Algorithm Complexity", "score": 150.0, "weight": 0.25},
        {"factor": "Data Complexity", "score": 200.0, "weight": 0.20},
        {"factor": "Technology Complexity", "score": 120.0, "weight": 0.20},
        {"factor": "Scope Complexity", "score": 100.0, "weight": 0.15},
        {"factor": "Research Complexity", "score": 110.0, "weight": 0.10},
        {"factor": "Deployment Complexity", "score": 100.0, "weight": 0.10},
    ]
    high_score = complexity_service.calculate_score(extreme_high_factors)
    assert high_score == 100.0

    # Test extreme negative factors
    extreme_low_factors = [
        {"factor": "Algorithm Complexity", "score": -50.0, "weight": 0.25},
        {"factor": "Data Complexity", "score": -10.0, "weight": 0.20},
        {"factor": "Technology Complexity", "score": 0.0, "weight": 0.20},
        {"factor": "Scope Complexity", "score": 0.0, "weight": 0.15},
        {"factor": "Research Complexity", "score": -20.0, "weight": 0.10},
        {"factor": "Deployment Complexity", "score": 0.0, "weight": 0.10},
    ]
    low_score = complexity_service.calculate_score(extreme_low_factors)
    assert low_score == 0.0


def test_complexity_classification_thresholds():
    """2. Complexity classification follows documented thresholds."""
    assert complexity_service.classify_complexity(0.0) == "Low"
    assert complexity_service.classify_complexity(25.0) == "Low"
    assert complexity_service.classify_complexity(30.0) == "Low"

    assert complexity_service.classify_complexity(30.1) == "Moderate"
    assert complexity_service.classify_complexity(45.0) == "Moderate"
    assert complexity_service.classify_complexity(60.0) == "Moderate"

    assert complexity_service.classify_complexity(60.1) == "High"
    assert complexity_service.classify_complexity(75.0) == "High"
    assert complexity_service.classify_complexity(80.0) == "High"

    assert complexity_service.classify_complexity(80.1) == "Very High"
    assert complexity_service.classify_complexity(95.0) == "Very High"
    assert complexity_service.classify_complexity(100.0) == "Very High"


def test_deterministic_scoring():
    """3. Same inputs produce exact same deterministic score."""
    title = "Leaf Disease Classifier"
    desc = "Detect plant leaf infections from field photographs using transfer learning."
    domain = "Computer Vision"
    algos = [{"name": "ResNet", "metadata": {"name": "ResNet", "complexity": "Medium"}}]
    datasets = [{"id": "ds_leaf_01", "name": "PlantVillage"}]
    techs = [
        {"name": "PyTorch", "category": "Deep Learning Framework", "source": "knowledge_base"},
        {"name": "OpenCV", "category": "Computer Vision Library", "source": "implementation_reasoning"}
    ]

    res1 = complexity_service.estimate_complexity(
        title=title, description=desc, domain=domain,
        algorithms=algos, datasets=datasets, technologies=techs
    )
    res2 = complexity_service.estimate_complexity(
        title=title, description=desc, domain=domain,
        algorithms=algos, datasets=datasets, technologies=techs
    )

    assert res1["score"] == res2["score"]
    assert res1["level"] == res2["level"]
    assert res1["estimated_effort"] == res2["estimated_effort"]
    assert len(res1["factors"]) == len(res2["factors"])
    for f1, f2 in zip(res1["factors"], res2["factors"]):
        assert f1["score"] == f2["score"]
        assert f1["factor"] == f2["factor"]


def test_algorithm_complexity_impact():
    """4. Algorithm complexity affects the score (classical ML vs deep transformer)."""
    classical_algos = [
        {"name": "Logistic Regression", "metadata": {"name": "Logistic Regression", "complexity": "Low"}}
    ]
    transformer_algos = [
        {"name": "Vision Transformer", "metadata": {"name": "Vision Transformer", "complexity": "High"}}
    ]

    res_classical = complexity_service.estimate_complexity(
        title="Predictor", description="Simple prediction pipeline.", domain="General AI",
        algorithms=classical_algos
    )
    res_transformer = complexity_service.estimate_complexity(
        title="Predictor", description="Simple prediction pipeline.", domain="General AI",
        algorithms=transformer_algos
    )

    algo_score_classical = next(f["score"] for f in res_classical["factors"] if f["factor"] == "Algorithm Complexity")
    algo_score_transformer = next(f["score"] for f in res_transformer["factors"] if f["factor"] == "Algorithm Complexity")

    assert algo_score_transformer > algo_score_classical
    assert res_transformer["score"] > res_classical["score"]


def test_dataset_complexity_impact():
    """5. Dataset complexity affects the score (tabular vs uncurated/missing datasets)."""
    # Provided structured dataset vs zero datasets available
    res_with_data = complexity_service.estimate_complexity(
        title="Project", description="Predict outcomes from structured csv tabular data.", domain="General AI",
        datasets=[{"id": "ds_tab_01", "name": "TabularData"}]
    )
    res_no_data = complexity_service.estimate_complexity(
        title="Project", description="Predict outcomes from structured csv tabular data.", domain="General AI",
        datasets=[]  # Missing datasets require custom collection
    )

    data_score_with = next(f["score"] for f in res_with_data["factors"] if f["factor"] == "Data Complexity")
    data_score_no = next(f["score"] for f in res_no_data["factors"] if f["factor"] == "Data Complexity")

    assert data_score_no > data_score_with


def test_technology_complexity_impact():
    """6. Technology/integration complexity affects the score."""
    minimal_stack = [
        {"name": "Python", "category": "Programming Language"}
    ]
    complex_stack = [
        {"name": "Python", "category": "Programming Language"},
        {"name": "PyTorch", "category": "Deep Learning Framework"},
        {"name": "FastAPI", "category": "API Framework"},
        {"name": "React", "category": "Client Layer"},
        {"name": "ChromaDB", "category": "Vector Database"},
        {"name": "Docker", "category": "Deployment & Containerization"}
    ]

    res_min = complexity_service.estimate_complexity(
        title="System", description="Analysis system.", domain="General AI",
        technologies=minimal_stack
    )
    res_complex = complexity_service.estimate_complexity(
        title="System", description="Analysis system.", domain="General AI",
        technologies=complex_stack
    )

    tech_score_min = next(f["score"] for f in res_min["factors"] if f["factor"] == "Technology / Integration Complexity")
    tech_score_complex = next(f["score"] for f in res_complex["factors"] if f["factor"] == "Technology / Integration Complexity")

    assert tech_score_complex > tech_score_min
    assert res_complex["score"] > res_min["score"]


def test_deployment_complexity_impact():
    """7. Deployment complexity affects the score (batch vs real-time edge/mobile)."""
    res_batch = complexity_service.estimate_complexity(
        title="Offline Processor", description="Offline batch reporting tool.", domain="General AI"
    )
    res_edge = complexity_service.estimate_complexity(
        title="Edge Detector", description="Real-time mobile inference on embedded raspberry edge device.", domain="General AI"
    )

    dep_score_batch = next(f["score"] for f in res_batch["factors"] if f["factor"] == "Deployment Complexity")
    dep_score_edge = next(f["score"] for f in res_edge["factors"] if f["factor"] == "Deployment Complexity")

    assert dep_score_edge > dep_score_batch


def test_research_complexity_impact():
    """8. Research complexity accounts for benchmark evidence."""
    res_sparse = complexity_service.estimate_complexity(
        title="Novel Domain", description="Novel domain without benchmarks.", domain="General AI",
        papers=[]
    )
    res_established = complexity_service.estimate_complexity(
        title="Standard Domain", description="Standard domain with rich literature.", domain="General AI",
        papers=[{"id": "p1", "title": "Paper 1"}, {"id": "p2", "title": "Paper 2"}, {"id": "p3", "title": "Paper 3"}]
    )

    research_sparse = next(f["score"] for f in res_sparse["factors"] if f["factor"] == "Research & Experimentation Complexity")
    research_established = next(f["score"] for f in res_established["factors"] if f["factor"] == "Research & Experimentation Complexity")

    assert research_sparse > research_established


def test_similar_project_signal():
    """9. Similar-project difficulty calibrates the research factor."""
    res_beginner = complexity_service.estimate_complexity(
        title="Student App", description="Introductory educational tool.", domain="General AI",
        similar_projects=[{"id": "sp1", "metadata": {"difficulty": "Beginner"}}]
    )
    res_advanced = complexity_service.estimate_complexity(
        title="Student App", description="Introductory educational tool.", domain="General AI",
        similar_projects=[{"id": "sp2", "metadata": {"difficulty": "Advanced"}}]
    )

    score_beg = next(f["score"] for f in res_beginner["factors"] if f["factor"] == "Research & Experimentation Complexity")
    score_adv = next(f["score"] for f in res_advanced["factors"] if f["factor"] == "Research & Experimentation Complexity")

    assert score_adv > score_beg


def test_traceability_no_fabrication():
    """10. Missing information does not cause fabricated data."""
    res = complexity_service.estimate_complexity(
        title="Minimal Idea", description="Just an idea.", domain="General AI",
        algorithms=[], datasets=[], papers=[], similar_projects=[], technologies=[]
    )

    evidence = res["evidence"]
    assert evidence["algorithms"] == []
    assert evidence["datasets"] == []
    assert evidence["papers"] == []
    assert evidence["similar_projects"] == []
    assert evidence["domain"] == "General AI"


def test_estimated_effort_structure():
    """11. Estimated effort is a range, not false precision."""
    res = complexity_service.estimate_complexity(
        title="App", description="Some application.", domain="Computer Vision"
    )
    effort = res["estimated_effort"]
    assert "min_hours" in effort
    assert "max_hours" in effort
    assert "unit" in effort
    assert effort["unit"] == "hours"
    assert effort["min_hours"] < effort["max_hours"]
    assert "estimated_weeks" in effort


def test_key_challenges_returned():
    """12. Key challenges are returned and tailored."""
    res = complexity_service.estimate_complexity(
        title="Vision App", description="Detect disease in plant leaves.", domain="Computer Vision",
        algorithms=[{"name": "Convolutional Neural Network"}]
    )
    challenges = res["key_challenges"]
    assert isinstance(challenges, list)
    assert len(challenges) > 0
    assert any("visual" in c.lower() or "overfitting" in c.lower() or "lighting" in c.lower() for c in challenges)


def test_assumptions_and_limitations():
    """13. Assumptions and limitations are structured under KNOWN, ESTIMATED, UNKNOWN."""
    res = complexity_service.estimate_complexity(
        title="Medical Diagnosis", description="Diagnose conditions from MRI scans.", domain="Healthcare AI",
        algorithms=[{"name": "ResNet"}], datasets=[{"id": "ds_mri_01"}]
    )
    assumptions_dict = res["assumptions_and_limitations"]
    assert "known" in assumptions_dict
    assert "estimated" in assumptions_dict
    assert "unknown" in assumptions_dict
    assert len(assumptions_dict["known"]) > 0
    assert len(assumptions_dict["unknown"]) > 0


# ============================================================
# INTEGRATION TESTS: /api/v1/project/analyze ENDPOINT
# ============================================================

@pytest.mark.asyncio
async def test_project_analyze_includes_complexity(async_client):
    """14 & 15. Complexity output is included in /project/analyze and preserves Step 1-4 fields."""
    # 1. Register user & get token
    reg_payload = {
        "email": "step5_tester@example.com",
        "password": "securepassword123",
        "full_name": "Step 5 QA"
    }
    reg_resp = await async_client.post("/api/v1/auth/register", json=reg_payload)
    token = reg_resp.json()["data"]["token"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Analyze project request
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

    # Verify Step 1-4 fields remain intact
    assert "project_id" in data
    assert "title" in data
    assert data["domain"] == "Computer Vision"
    assert "analysis" in data
    assert "papers" in data
    assert "datasets" in data
    assert "algorithms" in data
    assert "technologies" in data
    assert "roadmap" in data

    # Verify Step 5 Complexity additions
    assert "complexity" in data
    comp = data["complexity"]
    assert "score" in comp
    assert 0 <= comp["score"] <= 100
    assert comp["level"] in ["Low", "Moderate", "High", "Very High"]
    assert "factors" in comp
    assert len(comp["factors"]) == 6
    assert "estimated_effort" in comp
    assert "min_hours" in comp["estimated_effort"]
    assert "max_hours" in comp["estimated_effort"]
    assert "key_challenges" in comp
    assert "assumptions" in comp
    assert "limitations" in comp
    assert "evidence" in comp
    assert comp["evidence"]["domain"] == "Computer Vision"

    # Also verify analysis object contains complexity
    assert "complexity" in data["analysis"]
    assert data["analysis"]["complexity"]["score"] == comp["score"]
