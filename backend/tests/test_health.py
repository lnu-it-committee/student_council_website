"""Тести ендпоінта перевірки стану сервісу ``GET /health``."""

import httpx


async def test_health_returns_ok_and_connected_database(client: httpx.AsyncClient) -> None:
    """``/health`` відповідає ``200`` і показує, що з'єднання з базою працює."""
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}
