import pytest


@pytest.mark.asyncio
async def test_project_analyze_and_endpoints(async_client):
    # Register & get auth token
    reg_payload = {
        "email": "ai_dev@example.com",
        "password": "mypassword123",
        "full_name": "AI Developer"
    }
    reg_resp = await async_client.post("/api/v1/auth/register", json=reg_payload)
    token = reg_resp.json()["data"]["token"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Analyze project idea
    analyze_payload = {
        "title": "Autonomous Medical Image Segmentation",
        "description": "Using Vision Transformers for MRI tumor segmentation with RAG recommendations.",
        "domain": "Computer Vision"
    }
    mock_analysis_json = """{
        "domain": "Computer Vision",
        "feasibility_score": 88,
        "project_summary": "Vision Transformer system for MRI segmentation.",
        "innovation_highlights": ["Self-attention on medical slices"],
        "recommended_models": ["Vision Transformer", "U-Net"],
        "recommended_datasets": [],
        "research_guidance": [],
        "risk_analysis": ["Data scarcity"],
        "improvements": ["Data augmentation"],
        "final_recommendation": "Strong clinical feasibility.",
        "status": "ready"
    }"""
    from unittest.mock import AsyncMock, patch
    with patch("app.services.rag_service.llm_service.generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_analysis_json
        resp = await async_client.post("/api/v1/project/analyze", json=analyze_payload, headers=headers)
        assert resp.status_code == 200
    res_data = resp.json()
    assert res_data["status"] == "success"
    assert "analysis" in res_data["data"]
    assert "papers" in res_data["data"]
    assert "datasets" in res_data["data"]

    # 2. Roadmap Generation
    rm_resp = await async_client.post(
        "/api/v1/roadmap",
        json={"project_title": "Medical Imaging", "domain": "Computer Vision"}
    )
    assert rm_resp.status_code == 200
    assert rm_resp.json()["status"] == "success"

    # 3. Architecture Generation
    arch_resp = await async_client.post(
        "/api/v1/architecture",
        json={"project_title": "Medical Imaging", "domain": "Computer Vision"}
    )
    assert arch_resp.status_code == 200
    assert arch_resp.json()["status"] == "success"
