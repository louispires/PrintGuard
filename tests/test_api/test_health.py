"""Tests for API health endpoints."""

import pytest


class TestHealthEndpoint:
    """Tests for the health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check_returns_ok(self) -> None:
        """Health endpoint should return 200 OK status.
        
        TODO: Implement once client fixture is configured.
        """
        # response = await client.get("/")
        # assert response.status_code == 200
        pytest.skip("Requires configured client fixture")

    @pytest.mark.asyncio
    async def test_health_response_format(self) -> None:
        """Health endpoint should return expected JSON format.
        
        TODO: Implement once client fixture is configured.
        """
        # response = await client.get("/")
        # data = response.json()
        # assert "status" in data
        pytest.skip("Requires configured client fixture")
