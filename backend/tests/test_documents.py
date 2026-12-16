import httpx


async def test_documents_crud_filter_and_pagination(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    first = await client.post(
        "/documents",
        json={
            "title": "Положення про Студраду",
            "category": "Положення",
            "file_url": "https://example.com/reg.pdf",
        },
        headers=auth_headers,
    )
    second = await client.post(
        "/documents",
        json={
            "title": "Звіт за семестр",
            "category": "Звіти",
            "file_url": "http://example.com/report.pdf",
        },
        headers=auth_headers,
    )
    assert first.status_code == 201
    assert second.status_code == 201

    all_resp = await client.get("/documents")
    assert all_resp.status_code == 200
    assert [doc["id"] for doc in all_resp.json()] == [second.json()["id"], first.json()["id"]]

    filtered_resp = await client.get("/documents", params={"category": "Положення"})
    assert filtered_resp.status_code == 200
    assert [doc["title"] for doc in filtered_resp.json()] == ["Положення про Студраду"]

    paged_resp = await client.get("/documents", params={"skip": 1, "limit": 1})
    assert paged_resp.status_code == 200
    assert len(paged_resp.json()) == 1

    del_resp = await client.delete(f"/documents/{first.json()['id']}", headers=auth_headers)
    assert del_resp.status_code == 204

    missing_del_resp = await client.delete(f"/documents/{first.json()['id']}", headers=auth_headers)
    assert missing_del_resp.status_code == 404


async def test_documents_auth_and_validation(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    unauth_create = await client.post(
        "/documents",
        json={"title": "Doc", "category": "Звіти", "file_url": "https://example.com/a.pdf"},
    )
    unauth_delete = await client.delete("/documents/1")
    assert unauth_create.status_code == 401
    assert unauth_delete.status_code == 401

    for bad_url in ("javascript:alert(1)", "ftp://example.com/a.pdf", "https://"):
        bad_resp = await client.post(
            "/documents",
            json={"title": "Doc", "category": "Звіти", "file_url": bad_url},
            headers=auth_headers,
        )
        assert bad_resp.status_code == 422

    null_byte_resp = await client.post(
        "/documents",
        json={
            "title": "Bad\x00Title",
            "category": "Звіти",
            "file_url": "https://example.com/a.pdf",
        },
        headers=auth_headers,
    )
    assert null_byte_resp.status_code == 422

    overflow_del = await client.delete("/documents/2147483648", headers=auth_headers)
    assert overflow_del.status_code == 422
