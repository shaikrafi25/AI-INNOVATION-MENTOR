import io
from unittest.mock import AsyncMock, patch

import pytest
from pptx import Presentation

from app.integrations.paper_service import PaperService
from app.services.complexity_service import complexity_service
from app.services.ppt_service import ppt_service
from app.services.project_service import ProjectService, _in_memory_projects
from app.services.rag_service import _strip_markdown_fences, rag_service
from app.services.report_service import report_service
from app.services.vector_service import VectorService


def test_strip_markdown_fences_variants():
    assert _strip_markdown_fences('```json\n{"a": 1}\n```') == '{"a": 1}'
    assert _strip_markdown_fences('```\n{"a": 2}\n```') == '{"a": 2}'
    assert _strip_markdown_fences('{"a": 3}') == '{"a": 3}'


def test_canonical_domain_healthcare_tabular_scoring_and_penalty():
    query = "heart disease prediction using patient clinical data blood pressure cholesterol"
    rf = {
        "metadata": {
            "name": "Random Forest",
            "problem_types": "classification, prediction",
            "recommended_applications": "clinical prediction, heart disease",
        },
        "content": "ensemble classifier for tabular clinical records",
        "distance": 0.4,
    }
    cnn = {
        "metadata": {
            "name": "Convolutional Neural Network (CNN)",
            "problem_types": "image classification",
            "recommended_applications": "medical image, object detection",
        },
        "content": "deep convolutional network for images",
        "distance": 0.4,
    }
    rf_score = ProjectService._calculate_algorithm_score(rf, query, "Healthcare / Medical AI")
    cnn_score = ProjectService._calculate_algorithm_score(cnn, query, "Healthcare / Medical AI")
    assert rf_score > cnn_score

    # Verify negative suitability penalty actually lowers CNN score vs neutral algorithm
    neutral = {
        "metadata": {
            "name": "Decision Tree",
            "problem_types": "image classification",
            "recommended_applications": "medical image, object detection",
        },
        "content": "deep convolutional network for images",
        "distance": 0.4,
    }
    neutral_score = ProjectService._calculate_algorithm_score(neutral, query, "Healthcare / Medical AI")
    assert cnn_score < neutral_score


def test_complexity_baselines_include_canonical_domains():
    for domain in [
        "Healthcare / Medical AI",
        "Natural Language Processing",
        "LLM / RAG",
        "Speech / Audio",
        "Time Series",
        "Cybersecurity",
        "Robotics",
    ]:
        assert domain in complexity_service.DOMAIN_BASELINES


@pytest.mark.asyncio
async def test_paper_service_add_sets_type_and_paper_id():
    service = PaperService()
    mock_add = AsyncMock()
    with patch("app.integrations.paper_service.get_database", return_value=None), \
         patch("app.integrations.paper_service.vector_service.add_document", mock_add):
        saved = await service.add_paper({
            "title": "Test Paper",
            "authors": ["Alice", "Bob"],
            "abstract": "Testing metadata.",
            "domain": "Computer Vision",
            "year": 2026,
            "url": "https://example.org/paper",
        })
    mock_add.assert_awaited_once()
    kwargs = mock_add.await_args.kwargs
    assert kwargs["metadata"]["type"] == "paper"
    assert kwargs["metadata"]["paper_id"] == saved["id"]


@pytest.mark.asyncio
async def test_paper_service_search_filters_type_paper_and_domain():
    service = PaperService()
    mock_search = AsyncMock(return_value={
        "ids": [["p1"]],
        "documents": [["Abstract text"]],
        "metadatas": [[{"title": "Vision Paper", "domain": "Computer Vision", "year": "2025", "authors": "A, B"}]],
        "distances": [[0.2]],
    })
    with patch("app.integrations.paper_service.vector_service.search", mock_search):
        results = await service.search_papers("leaf disease", domain="cv")
    assert len(results) == 1
    assert mock_search.await_args.kwargs["document_type"] == "paper"
    assert "Computer Vision" in mock_search.await_args.kwargs["domain"]


@pytest.mark.asyncio
async def test_vector_service_guards_empty_query_and_collection():
    vs = VectorService()
    res_empty = await vs.search("   ", n_results=5)
    assert res_empty["documents"] == [[]]

    with patch("app.services.vector_service.collection.count", return_value=0):
        res_zero = await vs.search("valid query", n_results=5)
        assert res_zero["documents"] == [[]]


@pytest.mark.asyncio
async def test_project_service_short_circuits_on_llm_error():
    ps = ProjectService()
    before_len = len(_in_memory_projects)
    with patch("app.services.project_service.resolve_project_domain", AsyncMock(return_value=("Computer Vision", "supplied", False))), \
         patch.object(ps, "_retrieve_knowledge", AsyncMock(return_value={"similar_projects": [], "recommended_algorithms": [], "relevant_datasets": [], "relevant_papers": []})), \
         patch("app.services.project_service.rag_service.generate_analysis", AsyncMock(return_value={"status": "error", "error": "429 RESOURCE_EXHAUSTED"})), \
         patch("app.services.project_service.rag_service.generate_roadmap", AsyncMock()) as mock_rm, \
         patch("app.services.project_service.get_database", return_value=None):
        result = await ps.analyze_project("Test", "Detect defects in images", "Computer Vision")
    assert result["analysis"]["status"] == "error"
    mock_rm.assert_not_awaited()
    assert len(_in_memory_projects) == before_len


def test_report_normalizer_handles_nulls_and_research_guidance_fallback():
    raw = {
        "title": "Null Guard Test",
        "domain": "LLM / RAG",
        "description": "Test description",
        "analysis": {
            "research_guidance": [{"paper": "RAG Foundations", "relevance": "Core baseline", "url": "https://example.org"}]
        },
        "complexity": {"score": 55, "level": "Moderate", "estimated_effort": None, "factors": None},
        "roadmap": {"total_estimated_hours": None, "phases": []},
    }
    report = report_service.normalize_project_analysis(raw)
    assert len(report.papers) == 1
    assert report.papers[0].title == "RAG Foundations"
    assert report.complexity.effort_min_hours == 60
    assert report.roadmap.total_hours_max == 120


def test_ppt_no_double_weeks_or_none_labels():
    raw = {
        "title": "PPT Hygiene Test",
        "domain": "LLM / RAG",
        "description": "Build a grounded RAG assistant.",
        "papers": [{"title": "Paper Without ID"}],
        "technologies": [{"name": "Python", "purpose": "Runtime"}],
        "complexity": {
            "score": 50.0,
            "level": "Moderate",
            "estimated_effort": {"min_hours": 60, "max_hours": 120, "estimated_weeks": "4-6 weeks (part-time)"},
        },
        "roadmap": {"phases": []},
    }
    pptx_bytes, _, _ = ppt_service.build_presentation(raw)
    prs = Presentation(io.BytesIO(pptx_bytes))
    all_text = "\n".join(
        shape.text
        for slide in prs.slides
        for shape in slide.shapes
        if shape.has_text_frame
    )
    table_text = "\n".join(
        cell.text
        for slide in prs.slides
        for shape in slide.shapes
        if shape.has_table
        for row in shape.table.rows
        for cell in row.cells
    )
    combined = all_text + "\n" + table_text
    assert "weeks Weeks" not in combined
    assert "(None)" not in combined
    assert "ID: None" not in combined


def test_rag_tags_unretrieved_datasets_as_general_recommendation():
    analysis = {
        "recommended_datasets": [{"name": "External Benchmark", "reason": "Suggested externally"}],
        "recommended_algorithms": [],
        "recommended_technologies": [],
        "research_guidance": [],
    }
    knowledge = {
        "relevant_papers": [],
        "relevant_datasets": [{"id": "ds_1", "metadata": {"title": "Indexed Dataset", "domain": "Computer Vision"}}],
        "recommended_algorithms": [],
    }
    enriched = rag_service._validate_and_enrich_traceability(analysis, knowledge, "Computer Vision")
    assert enriched["recommended_datasets"][0]["source_type"] == "general_recommendation"
