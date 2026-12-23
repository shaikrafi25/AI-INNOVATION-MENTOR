import pytest


@pytest.mark.asyncio
async def test_register_and_login(async_client):
    # 1. Register User
    reg_payload = {
        "email": "researcher@example.com",
        "password": "securepassword123",
        "full_name": "Test Researcher",
        "role": "researcher"
    }
    response = await async_client.post("/api/v1/auth/register", json=reg_payload)
    assert response.status_code == 201
    reg_data = response.json()
    assert reg_data["status"] == "success"
    assert "token" in reg_data["data"]
    token = reg_data["data"]["token"]["access_token"]

    # 2. Login User
    login_payload = {
        "email": "researcher@example.com",
        "password": "securepassword123"
    }
    login_resp = await async_client.post("/api/v1/auth/login", json=login_payload)
    assert login_resp.status_code == 200
    assert login_resp.json()["status"] == "success"

    # 3. Access Protected Profile Route
    headers = {"Authorization": f"Bearer {token}"}
    profile_resp = await async_client.get("/api/v1/auth/profile", headers=headers)
    assert profile_resp.status_code == 200
    assert profile_resp.json()["data"]["email"] == "researcher@example.com"
