"""Тести створення та видалення новин (``POST /news``, ``DELETE /news/{id}``).

Перевіряємо три речі:
    - без токена змінювати новини не можна (``401``);
    - з валідним токеном створення й видалення працюють;
    - захист від дублікатів повертає ``409 Conflict`` навіть тоді, коли
      заголовок і текст відрізняються лише регістром, пробілами
      або розділовими знаками.
"""

import httpx

NEWS = {
    "title": "Збори Студради",
    "content": "Запрошуємо всіх на загальні збори у четвер.",
}


async def test_create_news_without_token_returns_401(client: httpx.AsyncClient) -> None:
    """``POST /news`` без токена → ``401``, новина не створюється."""
    response = await client.post("/news", json=NEWS)

    assert response.status_code == 401
    assert (await client.get("/news")).json() == []


async def test_delete_news_without_token_returns_401(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """``DELETE /news/{id}`` без токена → ``401``, новина лишається в базі."""
    created = await client.post("/news", json=NEWS, headers=auth_headers)
    assert created.status_code == 201, created.text
    news_id = created.json()["id"]

    response = await client.delete(f"/news/{news_id}")

    assert response.status_code == 401
    assert (await client.get(f"/news/{news_id}")).status_code == 200


async def test_create_news_with_token(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """З валідним токеном новина створюється з ``source="manual"`` і з'являється в списку."""
    response = await client.post("/news", json=NEWS, headers=auth_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == NEWS["title"]
    assert body["content"] == NEWS["content"]
    assert body["source"] == "manual"
    assert body["published_at"]

    listed = (await client.get("/news")).json()
    assert [item["id"] for item in listed] == [body["id"]]


async def test_create_duplicate_news_returns_409(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Повторне створення тієї самої новини → ``409``, у базі лишається один запис."""
    first = await client.post("/news", json=NEWS, headers=auth_headers)
    duplicate = await client.post("/news", json=NEWS, headers=auth_headers)

    assert first.status_code == 201
    assert duplicate.status_code == 409
    assert len((await client.get("/news")).json()) == 1


async def test_duplicate_detection_ignores_case_spaces_and_punctuation(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Дублікат розпізнається, навіть якщо текст відрізняється регістром і пунктуацією."""
    await client.post("/news", json=NEWS, headers=auth_headers)

    response = await client.post(
        "/news",
        json={
            "title": "  ЗБОРИ   студради!!! ",
            "content": "запрошуємо всіх, на загальні збори у четвер",
        },
        headers=auth_headers,
    )

    assert response.status_code == 409


async def test_delete_news_with_token(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """З валідним токеном новина видаляється (``204``) і більше не знаходиться (``404``)."""
    created = await client.post("/news", json=NEWS, headers=auth_headers)
    assert created.status_code == 201, created.text
    news_id = created.json()["id"]

    response = await client.delete(f"/news/{news_id}", headers=auth_headers)

    assert response.status_code == 204
    assert (await client.get(f"/news/{news_id}")).status_code == 404


async def test_delete_missing_news_returns_404(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Видалення неіснуючої новини → ``404``."""
    response = await client.delete("/news/999999", headers=auth_headers)

    assert response.status_code == 404
