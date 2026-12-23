# app/tests/test_domain_and_retrieval.py

import pytest
from app.utils.domain_taxonomy import (
    CANONICAL_DOMAINS,
    normalize_domain,
    get_chromadb_domain_filter,
    resolve_project_domain,
)
from app.services.project_service import project_service
from app.services.vector_service import vector_service


@pytest.mark.asyncio
async def test_1_crop_disease_domain_and_retrieval():
    """
    Test 1:
    Input: 'Build an AI system to detect diseases from crop leaf images.'
    Expected:
    - Domain resolves to Agriculture or Computer Vision based on canonical taxonomy
    - Paper retrieval uses type=paper
    - Relevant papers are returned
    """
    title = "AI Crop Disease Detection"
    description = "Build an AI system to detect diseases from crop leaf images."

    # 1. Domain detection
    domain, source, gemini_called = await resolve_project_domain(
        title=title,
        description=description,
        supplied_domain=None,
    )
    assert domain in ["Agriculture", "Computer Vision"]
    assert domain in CANONICAL_DOMAINS

    # 2. Knowledge retrieval
    knowledge = await project_service._retrieve_knowledge(
        query=description,
        domain=domain,
    )
    papers = knowledge.get("relevant_papers", [])
    assert len(papers) > 0

    # Verify every returned paper has type='paper' in metadata
    for p in papers:
        meta = p.get("metadata", {})
        assert meta.get("type") == "paper"
        assert meta.get("title")


@pytest.mark.asyncio
async def test_2_rag_chatbot_domain_and_retrieval():
    """
    Test 2:
    Input: 'Build a chatbot that answers questions from research documents using RAG.'
    Expected:
    - Domain resolves to LLM / RAG or canonical equivalent
    - Paper retrieval uses the RAG-related domain
    - Relevant papers are returned
    """
    title = "RAG Research Document Chatbot"
    description = "Build a chatbot that answers questions from research documents using RAG."

    domain, source, gemini_called = await resolve_project_domain(
        title=title,
        description=description,
        supplied_domain=None,
    )
    assert domain in ["LLM / RAG", "Generative AI"]
    assert domain in CANONICAL_DOMAINS

    knowledge = await project_service._retrieve_knowledge(
        query=description,
        domain=domain,
    )
    papers = knowledge.get("relevant_papers", [])
    assert len(papers) > 0
    assert knowledge.get("paper_retrieval_mode") == "domain_filtered"

    # Verify RAG relevance
    paper_titles = [p.get("metadata", {}).get("title", "").lower() for p in papers]
    paper_domains = [p.get("metadata", {}).get("domain", "") for p in papers]
    # At least one paper title or domain mentions RAG or language models
    has_rag_signal = any(
        "rag" in t or "retrieval" in t or "language" in t or d in ["LLM_RAG", "retrieval augmented generation", "large language models"]
        for t, d in zip(paper_titles, paper_domains)
    )
    assert has_rag_signal


@pytest.mark.asyncio
async def test_3_explicit_domain_normalization_without_gemini():
    """
    Test 3:
    Explicit domain: project idea + domain supplied as 'Computer_Vision'
    Expected:
    - Normalizes to canonical 'Computer Vision'
    - Does not unnecessarily reclassify with Gemini (gemini_called=False)
    """
    title = "Traffic Camera Analyzer"
    description = "Detect vehicle speed and license plates from video feeds."
    supplied_domain = "Computer_Vision"

    domain, source, gemini_called = await resolve_project_domain(
        title=title,
        description=description,
        supplied_domain=supplied_domain,
    )
    assert domain == "Computer Vision"
    assert source == "supplied"
    assert gemini_called is False


@pytest.mark.asyncio
async def test_4_unknown_low_confidence_project_idea():
    """
    Test 4:
    Unknown/low-confidence project idea
    Expected:
    - Safe fallback to 'General AI'
    - No invented domain string
    """
    title = "Random Idea"
    description = "Do some miscellaneous stuff with various random things."

    domain, source, gemini_called = await resolve_project_domain(
        title=title,
        description=description,
        supplied_domain=None,
        llm_service=None,  # No LLM available -> must safely fall back
    )
    assert domain == "General AI"
    assert domain in CANONICAL_DOMAINS
    assert source == "fallback_default"


@pytest.mark.asyncio
async def test_5_domain_filtered_retrieval_known_domains():
    """
    Test 5:
    Domain-filtered retrieval
    Verify:
    - type='paper'
    - correct domain filter
    - non-empty results for known domains
    """
    known_domains = [
        "Computer Vision",
        "Healthcare / Medical AI",
        "LLM / RAG",
        "Natural Language Processing",
        "Machine Learning",
    ]

    for domain in known_domains:
        domain_filters = get_chromadb_domain_filter(domain)
        results = await vector_service.search(
            query=f"Advanced research and models in {domain}",
            n_results=3,
            document_type="paper",
            domain=domain_filters,
        )
        ids = results.get("ids", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        assert len(ids) > 0, f"Expected papers for domain {domain}"
        for m in metas:
            assert m.get("type") == "paper"
            assert m.get("domain") in domain_filters


@pytest.mark.asyncio
async def test_6_fallback_retrieval_when_no_domain_papers():
    """
    Test 6:
    Fallback retrieval
    Simulate a domain with no papers (e.g. 'Cybersecurity' or 'Education' which have 0 papers in ChromaDB):
    - System retries paper retrieval without domain filter
    - Response marks retrieval mode as 'fallback_unfiltered'
    - Non-empty papers returned
    - No fabricated papers
    """
    # Cybersecurity has 0 papers in ChromaDB (only datasets)
    domain = "Cybersecurity"
    domain_filter = get_chromadb_domain_filter(domain)

    # Confirm that direct domain-filtered paper search yields 0 papers
    direct_search = await vector_service.search(
        query="intrusion detection system network security",
        n_results=5,
        document_type="paper",
        domain=domain_filter,
    )
    assert len(direct_search.get("ids", [[]])[0]) == 0

    # Now verify that _retrieve_knowledge safely executes fallback_unfiltered
    knowledge = await project_service._retrieve_knowledge(
        query="intrusion detection system network security",
        domain=domain,
    )

    papers = knowledge.get("relevant_papers", [])
    assert len(papers) > 0
    assert knowledge.get("paper_retrieval_mode") == "fallback_unfiltered"

    # Verify that papers are real records from ChromaDB (all have valid metadata and content)
    for p in papers:
        meta = p.get("metadata", {})
        assert meta.get("type") == "paper"
        assert meta.get("title")
        assert len(p.get("content", "")) > 0
