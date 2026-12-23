# app/tests/test_rag_unified.py

"""
Focused tests for STEP 3 — Unified Canonical RAG Service & Grounded Analysis.

Covers:
- Test 1: /project/analyze uses canonical RAG service
- Test 2: /rag/analyze uses canonical RAG service
- Test 3: Grounded context construction (retrieved knowledge included in prompt)
- Test 4: Anti-hallucination / No fabrication when retrieval is empty
- Test 5: Controlled failure handling (no silent fallback or fake successful analysis on LLM error)
- Test 6: Source traceability preservation (metadata fields enriched and preserved)
- Test 7: Integration and backward compatibility
"""

import json
import pytest
from unittest.mock import AsyncMock, patch

from app.services.rag_service import rag_service as canonical_rag_service, RAGService
from app.integrations.rag_service import rag_service as legacy_rag_service
from app.services.project_service import project_service
from app.services.llm_service import LLMService


# ============================================================
# TEST 1 — UNIFIED SERVICE VERIFICATION
# ============================================================

@pytest.mark.asyncio
async def test_1_project_service_uses_canonical_rag():
    """
    Verify that project_service imports and uses the canonical RAGService
    from app.services.rag_service, and that app.integrations.rag_service
    is a direct reference to the canonical instance.
    """
    # 1. Verify legacy export delegates directly to canonical instance
    assert legacy_rag_service is canonical_rag_service
    assert isinstance(canonical_rag_service, RAGService)

    # 2. Verify project_service uses canonical rag_service
    from app.services.project_service import rag_service as ps_rag_service
    assert ps_rag_service is canonical_rag_service


@pytest.mark.asyncio
async def test_1b_project_analyze_invokes_canonical_rag(async_client):
    """
    Verify /api/v1/project/analyze executes through the canonical RAG service.
    """
    mock_llm_response = json.dumps({
        "domain": "Computer Vision",
        "feasibility_score": 90,
        "project_summary": "Advanced automated visual defect inspection system.",
        "innovation_highlights": ["Self-supervised anomaly detection"],
        "recommended_models": ["YOLOv8", "U-Net"],
        "recommended_datasets": [{"name": "MVTec AD", "reason": "Standard benchmark", "source": "mvtec"}],
        "research_guidance": [{"paper": "Anomaly Detection Survey", "relevance": "Provides baseline", "url": "https://arxiv.org/abs/2101.0001"}],
        "risk_analysis": ["Lighting variations"],
        "improvements": ["Edge optimization"],
        "final_recommendation": "Feasible and highly impactful project.",
        "status": "ready"
    })

    with patch.object(canonical_rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = mock_llm_response

        # Register & get auth token
        reg_payload = {
            "email": "unified_test@example.com",
            "password": "securepassword123",
            "full_name": "Unified Tester"
        }
        reg_resp = await async_client.post("/api/v1/auth/register", json=reg_payload)
        token = reg_resp.json()["data"]["token"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        analyze_payload = {
            "title": "Industrial Defect Detection",
            "description": "Deep learning system for surface crack detection in manufacturing.",
            "domain": "Computer Vision"
        }

        resp = await async_client.post("/api/v1/project/analyze", json=analyze_payload, headers=headers)
        assert resp.status_code == 200
        res_json = resp.json()
        assert res_json["status"] == "success"
        assert res_json["data"]["analysis"]["domain"] == "Computer Vision"
        # Canonical service was invoked
        mock_generate.assert_called_once()


# ============================================================
# TEST 2 — RAG ENDPOINT VERIFICATION
# ============================================================

@pytest.mark.asyncio
async def test_2_rag_analyze_uses_canonical_service(async_client):
    """
    Verify /rag/analyze delegates to the canonical RAGService and returns grounded analysis.
    """
    from app.routers.rag import rag_service as router_rag_service
    assert router_rag_service is canonical_rag_service

    mock_llm_response = json.dumps({
        "domain": "NLP",
        "feasibility_score": 88,
        "project_summary": "Clinical entity extraction system using LLMs.",
        "innovation_highlights": ["Zero-shot clinical relation extraction"],
        "recommended_models": ["BioBERT"],
        "recommended_datasets": [],
        "research_guidance": [],
        "risk_analysis": ["Hallucinations in medical domain"],
        "improvements": ["Add confidence thresholds"],
        "final_recommendation": "Proceed with domain fine-tuning.",
        "status": "ready"
    })

    with patch.object(canonical_rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = mock_llm_response

        resp = await async_client.post(
            "/rag/analyze",
            json={"project_description": "A system to extract medical entities from doctor clinical notes."}
        )
        assert resp.status_code == 200
        data = resp.json()
        from app.utils.domain_taxonomy import CANONICAL_DOMAINS
        assert data["domain"] in CANONICAL_DOMAINS
        assert data["domain"] in ["Healthcare / Medical AI", "Natural Language Processing (NLP)"]
        assert data["status"] == "ready"
        mock_generate.assert_called_once()


# ============================================================
# TEST 3 — GROUNDED CONTEXT CONSTRUCTION
# ============================================================

def test_3_grounded_context_contains_retrieved_records():
    """
    Verify that canonical_rag_service.build_knowledge_context() constructs
    an evidence block containing actual retrieved papers, datasets, algorithms,
    and similar projects with accurate metadata.
    """
    knowledge = {
        "relevant_papers": [
            {
                "id": "paper_test_001",
                "content": "Attention mechanisms in neural machine translation.",
                "metadata": {
                    "title": "Attention Is All You Need",
                    "domain": "Natural Language Processing (NLP)",
                    "year": 2017,
                    "url": "https://arxiv.org/abs/1706.03762",
                    "authors": "Vaswani et al.",
                    "paper_id": "paper_test_001",
                    "type": "paper"
                }
            }
        ],
        "relevant_datasets": [
            {
                "id": "ds_test_001",
                "content": "Large movie review dataset for binary sentiment classification.",
                "metadata": {
                    "title": "IMDb Sentiment Dataset",
                    "domain": "Natural Language Processing (NLP)",
                    "task": "Sentiment Analysis",
                    "dataset_id": "ds_test_001",
                    "url": "https://ai.stanford.edu/~amaas/data/sentiment/",
                    "type": "dataset"
                }
            }
        ],
        "recommended_algorithms": [
            {
                "id": "algo_test_001",
                "metadata": {
                    "name": "Transformer Encoder",
                    "domain": "Natural Language Processing (NLP)",
                    "category": "Deep Learning Architecture",
                    "complexity": "O(N^2)",
                    "algorithm_id": "algo_test_001",
                    "type": "algorithm"
                }
            }
        ],
        "similar_projects": [
            {
                "id": "proj_test_001",
                "metadata": {
                    "title": "Multi-domain Sentiment Analyzer",
                    "domain": "Natural Language Processing (NLP)",
                    "difficulty": "Intermediate",
                    "project_id": "proj_test_001",
                    "type": "project"
                }
            }
        ]
    }

    context = canonical_rag_service.build_knowledge_context(knowledge)

    # Check papers section
    assert "Attention Is All You Need" in context
    assert "https://arxiv.org/abs/1706.03762" in context
    assert "paper_test_001" in context

    # Check datasets section
    assert "IMDb Sentiment Dataset" in context
    assert "https://ai.stanford.edu/~amaas/data/sentiment/" in context

    # Check algorithms section
    assert "Transformer Encoder" in context
    assert "O(N^2)" in context

    # Check projects section
    assert "Multi-domain Sentiment Analyzer" in context

    # Check prompt construction includes strict anti-hallucination instructions
    prompt = canonical_rag_service.build_analysis_prompt(
        title="Automated Review Summarizer",
        description="Summarizes e-commerce customer reviews using Transformers.",
        domain="Natural Language Processing (NLP)",
        knowledge_context=context
    )

    assert "STRICT GROUNDING & EVIDENCE RULES" in prompt
    assert "Do NOT invent fictional research papers" in prompt
    assert "Attention Is All You Need" in prompt


# ============================================================
# TEST 4 — ANTI-FABRICATION (NO FABRICATED CITATIONS)
# ============================================================

@pytest.mark.asyncio
async def test_4_no_fabrication_when_retrieval_empty():
    """
    Verify that when retrieval is empty, the service strips any hallucinated
    paper citations from research_guidance to prevent fabricated citations.
    """
    empty_knowledge = {
        "relevant_papers": [],
        "relevant_datasets": [],
        "recommended_algorithms": [],
        "similar_projects": []
    }

    # Simulate LLM hallucinating a fake paper despite prompt rules
    hallucinated_llm_output = json.dumps({
        "domain": "Cybersecurity",
        "feasibility_score": 80,
        "project_summary": "Network anomaly intrusion detection system.",
        "innovation_highlights": ["Self-healing graph firewalls"],
        "recommended_models": ["Isolation Forest"],
        "recommended_datasets": [],
        "research_guidance": [
            {
                "paper": "Deep Neural Defense Systems (Imaginary 2025)",
                "relevance": "Provides attack signature patterns",
                "url": "https://fake-arxiv.org/abs/9999.9999"
            }
        ],
        "risk_analysis": ["High false positive rate"],
        "improvements": ["Ensemble filtering"],
        "final_recommendation": "Promising direction.",
        "status": "ready"
    })

    with patch.object(canonical_rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = hallucinated_llm_output

        result = await canonical_rag_service.generate_analysis(
            title="AI Intrusion Detection",
            description="Detecting network anomalies using deep learning.",
            domain="Cybersecurity",
            knowledge=empty_knowledge
        )

        assert result["status"] == "ready"
        # The hallucinated paper citation must be stripped because no papers were retrieved
        assert result["research_guidance"] == []


# ============================================================
# TEST 5 — CONTROLLED GEMINI FAILURE (NO SILENT FALLBACK)
# ============================================================

@pytest.mark.asyncio
async def test_5_gemini_failure_returns_explicit_error():
    """
    Simulate an LLM failure and verify that:
    1. canonical_rag_service returns status='error' with captured error details.
    2. Recommendations are empty (no fabricated fallback models/papers).
    3. No fake successful analysis is claimed.
    """
    with patch.object(canonical_rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        # Simulate LLM service error return
        mock_gen.return_value = "Error: 429 Resource has been exhausted (e.g. check quota)."

        result = await canonical_rag_service.generate_analysis(
            title="Smart Agriculture Vision",
            description="Leaf health inspection.",
            domain="Agriculture",
            knowledge={}
        )

        assert result["status"] == "error"
        assert "429 Resource has been exhausted" in result["error"]
        # Ensure no fabricated models or papers were injected
        assert result["recommended_models"] == []
        assert result["recommended_datasets"] == []
        assert result["research_guidance"] == []
        assert "Analysis failed due to LLM service error" in result["final_recommendation"]


@pytest.mark.asyncio
async def test_5b_gemini_exception_handled_cleanly():
    """
    Simulate an unhandled exception in LLM call and verify explicit error status.
    """
    with patch.object(canonical_rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.side_effect = RuntimeError("Network connection to Gemini API timed out")

        result = await canonical_rag_service.generate_analysis(
            title="Smart Agriculture Vision",
            description="Leaf health inspection.",
            domain="Agriculture",
            knowledge={}
        )

        assert result["status"] == "error"
        assert "timed out" in result["error"]
        assert result["recommended_models"] == []
        assert result["recommended_datasets"] == []


# ============================================================
# TEST 6 — SOURCE TRACEABILITY PRESERVATION
# ============================================================

@pytest.mark.asyncio
async def test_6_source_traceability_preserved():
    """
    Verify that recommended items returned from the knowledge base preserve
    their source metadata (url, paper_id, dataset_id, domain, type).
    """
    knowledge = {
        "relevant_papers": [
            {
                "id": "paper_cv_100",
                "metadata": {
                    "title": "U-Net: Convolutional Networks for Biomedical Image Segmentation",
                    "domain": "Healthcare AI",
                    "year": 2015,
                    "url": "https://arxiv.org/abs/1505.04597",
                    "paper_id": "paper_cv_100",
                    "type": "paper"
                }
            }
        ],
        "relevant_datasets": [
            {
                "id": "dataset_cv_200",
                "metadata": {
                    "title": "ISIC Melanoma Classification Dataset",
                    "domain": "Healthcare AI",
                    "task": "Skin Lesion Classification",
                    "url": "https://isic-archive.com",
                    "dataset_id": "dataset_cv_200",
                    "type": "dataset"
                }
            }
        ],
        "recommended_algorithms": [],
        "similar_projects": []
    }

    mock_llm_response = json.dumps({
        "domain": "Healthcare AI",
        "feasibility_score": 92,
        "project_summary": "Biomedical lesion segmentation using deep CNNs.",
        "innovation_highlights": ["Attention gated skip connections"],
        "recommended_models": ["U-Net"],
        "recommended_datasets": [
            {
                "name": "ISIC Melanoma Classification Dataset",
                "reason": "Gold-standard dermoscopic benchmark",
                "source": "ISIC Archive"
            }
        ],
        "research_guidance": [
            {
                "paper": "U-Net: Convolutional Networks for Biomedical Image Segmentation",
                "relevance": "Provides the core encoder-decoder architectural blueprint.",
                "url": ""  # Missing in raw LLM output, must be enriched from retrieved metadata
            }
        ],
        "risk_analysis": ["Data imbalance"],
        "improvements": ["Focal Tversky loss"],
        "final_recommendation": "Highly feasible biomedical application.",
        "status": "ready"
    })

    with patch.object(canonical_rag_service.llm_service, "generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_llm_response

        result = await canonical_rag_service.generate_analysis(
            title="Biomedical Image Segmentation",
            description="Segmenting skin lesions using U-Net.",
            domain="Healthcare AI",
            knowledge=knowledge
        )

        assert result["status"] == "ready"

        # Check paper traceability
        assert len(result["research_guidance"]) == 1
        paper_ref = result["research_guidance"][0]
        assert paper_ref["paper"] == "U-Net: Convolutional Networks for Biomedical Image Segmentation"
        assert paper_ref["url"] == "https://arxiv.org/abs/1505.04597"
        assert paper_ref["paper_id"] == "paper_cv_100"
        assert paper_ref["domain"] == "Healthcare AI"
        assert paper_ref["type"] == "paper"

        # Check dataset traceability
        assert len(result["recommended_datasets"]) == 1
        ds_ref = result["recommended_datasets"][0]
        assert ds_ref["name"] == "ISIC Melanoma Classification Dataset"
        assert ds_ref["dataset_id"] == "dataset_cv_200"
        assert ds_ref["url"] == "https://isic-archive.com"
        assert ds_ref["domain"] == "Healthcare AI"
        assert ds_ref["type"] == "dataset"
