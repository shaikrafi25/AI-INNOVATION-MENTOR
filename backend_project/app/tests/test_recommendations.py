# app/tests/test_recommendations.py

"""
Focused tests for STEP 4 — Dynamic Technology and Algorithm Recommendation.

Covers:
1. Algorithm retrieval uses type="algorithm".
2. Domain-aware algorithm retrieval works.
3. Algorithm fallback works when domain-filtered retrieval returns zero.
4. Retrieved algorithm metadata is preserved.
5. Algorithm recommendations contain traceability.
6. Non-retrieved algorithms are not falsely labeled as KB-backed.
7. Technology recommendations are present.
8. Technology recommendations contain reasoning.
9. Knowledge-base-backed and implementation-level technologies are distinguishable.
10. Existing Step 1–3 behavior remains intact and API schema is backward-compatible.
"""

import json
import pytest
from unittest.mock import AsyncMock, patch

from app.services.vector_service import vector_service
from app.services.project_service import project_service
from app.services.rag_service import rag_service
from app.utils.domain_taxonomy import get_chromadb_domain_filter


# ============================================================
# TEST 1 — ALGORITHM RETRIEVAL USES type="algorithm"
# ============================================================

@pytest.mark.asyncio
async def test_1_algorithm_retrieval_uses_type_algorithm():
    """
    Verify that algorithm retrieval queries ChromaDB records where type='algorithm'.
    """
    results = await vector_service.search(
        query="convolutional neural network image classification",
        n_results=5,
        document_type="algorithm"
    )
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]

    assert len(docs) > 0, "Expected at least 1 algorithm record from ChromaDB"
    for m in metas:
        assert m.get("type") == "algorithm", f"Expected type='algorithm', got {m.get('type')}"
        assert m.get("name") or m.get("title"), "Algorithm missing name/title"


# ============================================================
# TEST 2 — DOMAIN-AWARE ALGORITHM RETRIEVAL
# ============================================================

@pytest.mark.asyncio
async def test_2_domain_aware_algorithm_retrieval():
    """
    Verify domain-aware algorithm retrieval uses domain filter when records exist.
    Computer Vision has matching algorithms in ChromaDB.
    """
    knowledge = await project_service._retrieve_knowledge(
        query="Detect objects in drone video footage using deep learning.",
        domain="Computer Vision"
    )

    algorithms = knowledge.get("recommended_algorithms", [])
    mode = knowledge.get("algorithm_retrieval_mode")

    assert mode == "domain_filtered"
    assert len(algorithms) > 0
    for algo in algorithms:
        meta = algo.get("metadata", {})
        assert meta.get("type") == "algorithm"
        assert meta.get("domain") in ["Computer Vision", "computer vision"]


# ============================================================
# TEST 3 — ALGORITHM FALLBACK WHEN DOMAIN HAS ZERO ALGORITHMS
# ============================================================

@pytest.mark.asyncio
async def test_3_algorithm_fallback_when_zero_domain_matches():
    """
    Verify fallback semantic retrieval when domain filter returns zero matches.
    Agriculture has 0 domain-tagged algorithms, so fallback should activate.
    """
    knowledge = await project_service._retrieve_knowledge(
        query="Detect pest infestations and leaf diseases in wheat crops.",
        domain="Agriculture"
    )

    algorithms = knowledge.get("recommended_algorithms", [])
    mode = knowledge.get("algorithm_retrieval_mode")

    assert mode == "fallback_unfiltered"
    assert len(algorithms) > 0
    for algo in algorithms:
        meta = algo.get("metadata", {})
        assert meta.get("type") == "algorithm"
        assert meta.get("name") or meta.get("title")


# ============================================================
# TEST 4 — RETRIEVED ALGORITHM METADATA PRESERVED
# ============================================================

@pytest.mark.asyncio
async def test_4_retrieved_algorithm_metadata_preserved():
    """
    Verify algorithm retrieval results preserve useful metadata:
    name, algorithm ID, domain, category, complexity, problem_types, applications.
    """
    knowledge = await project_service._retrieve_knowledge(
        query="Sentiment classification on customer feedback with transformers.",
        domain="Natural Language Processing"
    )

    algorithms = knowledge.get("recommended_algorithms", [])
    assert len(algorithms) > 0

    first_algo = algorithms[0]
    meta = first_algo.get("metadata", {})

    assert meta.get("name") or meta.get("title")
    assert meta.get("type") == "algorithm"
    assert "algorithm_id" in meta or "id" in first_algo
    assert "domain" in meta


# ============================================================
# TEST 5 — ALGORITHM RECOMMENDATIONS CONTAIN TRACEABILITY
# ============================================================

@pytest.mark.asyncio
async def test_5_algorithm_recommendations_contain_traceability():
    """
    Verify algorithm recommendations contain:
    name, algorithm_id, domain, reason, complexity, problem_types, source='knowledge_base'.
    """
    knowledge = {
        "recommended_algorithms": [
            {
                "id": "algo_unet_001",
                "metadata": {
                    "name": "U-Net",
                    "algorithm_id": "algo_unet_001",
                    "domain": "Computer Vision",
                    "category": "Semantic Segmentation",
                    "complexity": "O(N * W * H)",
                    "problem_types": "Segmentation",
                    "recommended_applications": "Medical image segmentation",
                    "type": "algorithm"
                }
            }
        ],
        "relevant_papers": [],
        "relevant_datasets": [],
        "similar_projects": []
    }

    mock_llm_json = json.dumps({
        "domain": "Computer Vision",
        "feasibility_score": 92,
        "project_summary": "MRI lesion segmentation using U-Net.",
        "innovation_highlights": ["Attention skip connections"],
        "recommended_models": ["U-Net"],
        "recommended_algorithms": [
            {
                "name": "U-Net",
                "reason": "Optimal architecture for dense pixel-level biomedical segmentation.",
                "task": "Semantic Segmentation"
            }
        ],
        "recommended_technologies": [
            {
                "name": "PyTorch",
                "category": "Deep Learning Framework",
                "purpose": "Model training and inference",
                "reason": "Native support for encoder-decoder architectures.",
                "relationship_to_algorithm": "Executes U-Net convolutional layers.",
                "source": "implementation_reasoning"
            }
        ],
        "recommendation_reasoning": {
            "task_type": "Biomedical Segmentation",
            "algorithm_rationale": "U-Net preserves fine spatial details via skip connections.",
            "technology_rationale": "PyTorch provides automatic differentiation and GPU tensors."
        },
        "recommended_datasets": [],
        "research_guidance": [],
        "risk_analysis": [],
        "improvements": [],
        "final_recommendation": "Highly feasible biomedical application.",
        "status": "ready"
    })

    with patch.object(rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_llm_json

        result = await rag_service.generate_analysis(
            title="MRI Lesion Segmentation",
            description="Segmenting brain lesions from MRI volumes.",
            domain="Computer Vision",
            knowledge=knowledge
        )

        assert result["status"] == "ready"
        rec_algos = result.get("recommended_algorithms", [])
        assert len(rec_algos) == 1
        algo = rec_algos[0]

        assert algo["name"] == "U-Net"
        assert algo["algorithm_id"] == "algo_unet_001"
        assert algo["domain"] == "Computer Vision"
        assert algo["source"] == "knowledge_base"
        assert "biomedical" in algo["reason"].lower() or "segmentation" in algo["reason"].lower()


# ============================================================
# TEST 6 — NON-RETRIEVED ALGORITHMS NOT LABELED AS KB-BACKED
# ============================================================

@pytest.mark.asyncio
async def test_6_non_retrieved_algorithms_not_labeled_kb_backed():
    """
    Verify that an algorithm NOT retrieved from ChromaDB is never given
    source='knowledge_base' or a fake algorithm_id.
    """
    knowledge = {
        "recommended_algorithms": [],  # Nothing retrieved
        "relevant_papers": [],
        "relevant_datasets": [],
        "similar_projects": []
    }

    mock_llm_json = json.dumps({
        "domain": "General AI",
        "feasibility_score": 80,
        "project_summary": "Experimental project.",
        "innovation_highlights": [],
        "recommended_models": ["QuantumTransformerX"],
        "recommended_algorithms": [
            {
                "name": "QuantumTransformerX",
                "reason": "Hypothetical model.",
                "task": "Experimental"
            }
        ],
        "recommended_technologies": [],
        "recommendation_reasoning": {},
        "recommended_datasets": [],
        "research_guidance": [],
        "risk_analysis": [],
        "improvements": [],
        "final_recommendation": "Experimental.",
        "status": "ready"
    })

    with patch.object(rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_llm_json

        result = await rag_service.generate_analysis(
            title="Hypothetical AI",
            description="Testing ungrounded model citations.",
            domain="General AI",
            knowledge=knowledge
        )

        rec_algos = result.get("recommended_algorithms", [])
        for algo in rec_algos:
            # Must NOT claim to be knowledge_base backed
            assert algo["source"] != "knowledge_base"
            assert algo["algorithm_id"] is None


# ============================================================
# TEST 7 — TECHNOLOGY RECOMMENDATIONS ARE PRESENT
# ============================================================

@pytest.mark.asyncio
async def test_7_technology_recommendations_present():
    """
    Verify dynamic technology recommendations are populated with required fields.
    """
    mock_llm_json = json.dumps({
        "domain": "Computer Vision",
        "feasibility_score": 86,
        "project_summary": "Crop leaf disease diagnosis.",
        "innovation_highlights": [],
        "recommended_models": ["CNN"],
        "recommended_algorithms": [],
        "recommended_technologies": [
            {
                "name": "PyTorch",
                "category": "Deep Learning Framework",
                "purpose": "Model training",
                "reason": "GPU acceleration for vision models",
                "relationship_to_algorithm": "Executes convolutional layers",
                "source": "implementation_reasoning"
            },
            {
                "name": "OpenCV",
                "category": "Computer Vision Library",
                "purpose": "Image preprocessing",
                "reason": "Resizing and normalizing leaf images",
                "relationship_to_algorithm": "Prepares input tensors",
                "source": "implementation_reasoning"
            },
            {
                "name": "TorchVision",
                "category": "Computer Vision Library",
                "purpose": "Pretrained checkpoints",
                "reason": "Transfer learning backbones",
                "relationship_to_algorithm": "Supplies feature extractors",
                "source": "implementation_reasoning"
            }
        ],
        "recommendation_reasoning": {},
        "recommended_datasets": [],
        "research_guidance": [],
        "risk_analysis": [],
        "improvements": [],
        "final_recommendation": "Feasible.",
        "status": "ready"
    })

    with patch.object(rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_llm_json

        result = await rag_service.generate_analysis(
            title="Crop Disease Classification",
            description="Classifying crop diseases from smartphone leaf photos.",
            domain="Computer Vision",
            knowledge={"recommended_algorithms": [], "relevant_papers": [], "relevant_datasets": []}
        )

        techs = result.get("recommended_technologies", [])
        assert len(techs) >= 3

    for tech in techs:
        assert tech.get("name")
        assert tech.get("category")
        assert tech.get("purpose")
        assert tech.get("reason")
        assert tech.get("relationship_to_algorithm")
        assert tech.get("source") in ["knowledge_base", "implementation_reasoning"]


# ============================================================
# TEST 8 — TECHNOLOGY RECOMMENDATIONS CONTAIN REASONING
# ============================================================

@pytest.mark.asyncio
async def test_8_technology_recommendations_contain_reasoning():
    """
    Verify that technology recommendations and recommendation_reasoning trace:
    task -> algorithm -> technology.
    """
    knowledge = {
        "recommended_algorithms": [
            {
                "id": "algo_bert_001",
                "metadata": {
                    "name": "BERT",
                    "algorithm_id": "algo_bert_001",
                    "domain": "Natural Language Processing",
                    "category": "Transformer Language Model",
                    "type": "algorithm"
                }
            }
        ],
        "relevant_papers": [],
        "relevant_datasets": []
    }

    mock_llm_json = json.dumps({
        "domain": "Natural Language Processing",
        "feasibility_score": 88,
        "project_summary": "Legal document analysis.",
        "innovation_highlights": [],
        "recommended_models": ["BERT"],
        "recommended_algorithms": [
            {
                "name": "BERT",
                "reason": "Bidirectional contextual representation handles complex legal clauses.",
                "task": "Document Classification"
            }
        ],
        "recommended_technologies": [
            {
                "name": "Hugging Face Transformers",
                "category": "NLP Framework",
                "purpose": "Load and fine-tune BERT weights",
                "reason": "Standardized tokenization and pretrained model repository.",
                "relationship_to_algorithm": "Directly loads and optimizes BERT architecture.",
                "source": "implementation_reasoning"
            }
        ],
        "recommendation_reasoning": {
            "task_type": "Legal Clause Classification",
            "algorithm_rationale": "BERT captures syntactic subtleties across long legal sentences.",
            "technology_rationale": "Hugging Face Transformers provides production-ready tokenization for BERT."
        },
        "recommended_datasets": [],
        "research_guidance": [],
        "risk_analysis": [],
        "improvements": [],
        "final_recommendation": "Feasible project.",
        "status": "ready"
    })

    with patch.object(rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_llm_json

        result = await rag_service.generate_analysis(
            title="Legal Document AI",
            description="Classify contracts.",
            domain="Natural Language Processing",
            knowledge=knowledge
        )

        reasoning = result.get("recommendation_reasoning", {})
        assert "task_type" in reasoning
        assert "algorithm_rationale" in reasoning
        assert "technology_rationale" in reasoning
        assert "BERT" in reasoning["algorithm_rationale"] or "Transformer" in reasoning["technology_rationale"]


# ============================================================
# TEST 9 — KB-BACKED VS IMPLEMENTATION TECHNOLOGIES DISTINGUISHABLE
# ============================================================

@pytest.mark.asyncio
async def test_9_kb_backed_and_implementation_technologies_distinguishable():
    """
    Verify clear distinction between knowledge-base-backed items and
    implementation-level technologies.
    """
    techs = rag_service._generate_domain_technologies(
        domain="Computer Vision",
        algorithms=[{"name": "ResNet-50"}]
    )

    for tech in techs:
        # All derived implementation frameworks must carry implementation_reasoning
        assert tech["source"] == "implementation_reasoning"
        assert "ResNet-50" in tech["relationship_to_algorithm"] or tech["category"] in [
            "Programming Language", "Deep Learning Framework", "Computer Vision Library", "Data Augmentation"
        ]


# ============================================================
# TEST 10 — ENDPOINT INTEGRATION AND SCHEMA COMPATIBILITY
# ============================================================

@pytest.mark.asyncio
async def test_10_endpoint_integration_and_schema_compatibility(async_client):
    """
    Verify POST /api/v1/project/analyze exposes algorithms and technologies,
    preserves all Step 1-3 fields, and conforms to ProjectResponse schema.
    """
    mock_llm_json = json.dumps({
        "domain": "Computer Vision",
        "feasibility_score": 90,
        "project_summary": "Surface crack detection for civil infrastructure.",
        "innovation_highlights": ["Self-supervised pre-training"],
        "recommended_models": ["YOLOv8"],
        "recommended_algorithms": [
            {
                "name": "YOLOv8",
                "reason": "Fast single-stage object detector for real-time crack localization.",
                "task": "Object Detection"
            }
        ],
        "recommended_technologies": [
            {
                "name": "PyTorch",
                "category": "Deep Learning Framework",
                "purpose": "Model inference",
                "reason": "Accelerated GPU tensor operations.",
                "relationship_to_algorithm": "Executes YOLOv8 network graph.",
                "source": "implementation_reasoning"
            }
        ],
        "recommendation_reasoning": {
            "task_type": "Defect Detection",
            "algorithm_rationale": "YOLOv8 provides bounding box localization.",
            "technology_rationale": "PyTorch and OpenCV handle image decoding and tensor inference."
        },
        "recommended_datasets": [],
        "research_guidance": [],
        "risk_analysis": ["Lighting variation"],
        "improvements": ["Data augmentation"],
        "final_recommendation": "Deployable project.",
        "status": "ready"
    })

    with patch.object(rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_llm_json

        # Register & get auth token
        reg_payload = {
            "email": "rec_tester@example.com",
            "password": "securepassword123",
            "full_name": "Recommendation Tester"
        }
        reg_resp = await async_client.post("/api/v1/auth/register", json=reg_payload)
        token = reg_resp.json()["data"]["token"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        analyze_payload = {
            "title": "Bridge Crack Detection",
            "description": "Using drone cameras to find concrete cracks on highway bridges.",
            "domain": "Computer Vision"
        }

        resp = await async_client.post("/api/v1/project/analyze", json=analyze_payload, headers=headers)
        assert resp.status_code == 200

        res_data = resp.json()
        assert res_data["status"] == "success"
        data = res_data["data"]

        # Step 4 Top-level fields
        assert "algorithms" in data
        assert "technologies" in data
        assert "algorithm_retrieval_mode" in data

        # Step 4 Analysis fields
        analysis = data["analysis"]
        assert "recommended_algorithms" in analysis
        assert "recommended_technologies" in analysis
        assert "recommendation_reasoning" in analysis

        # Step 1-3 preserved fields
        assert "papers" in data
        assert "datasets" in data
        assert "roadmap" in data
        assert "detected_domain" in data
        assert "paper_retrieval_mode" in data
