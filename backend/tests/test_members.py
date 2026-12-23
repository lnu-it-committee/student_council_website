import httpx


async def test_members_crud_ordering_and_pagination(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    second = await client.post(
        "/members",
        json={
            "name": "Богдан",
            "group": "ПМІ-21",
            "role": "Голова ІТ-комітету",
            "committee": "ІТ-комітет",
            "bio": "Опис",
            "photo_url": "https://example.com/photo.jpg",
            "telegram_url": "https://t.me/bohdan",
            "display_order": 2,
        },
        headers=auth_headers,
    )
    first = await client.post(
        "/members",
        json={
            "name": "Аліна",
            "group": "ПМІ-31",
            "role": "Голова Студради",
            "bio": "Опис голови",
            "display_order": 1,
        },
        headers=auth_headers,
    )
    assert second.status_code == 201
    assert first.status_code == 201

    list_resp = await client.get("/members")
    assert list_resp.status_code == 200
    assert [m["name"] for m in list_resp.json()] == ["Аліна", "Богдан"]

    paged_resp = await client.get("/members", params={"skip": 1, "limit": 1})
    assert paged_resp.status_code == 200
    assert [m["name"] for m in paged_resp.json()] == ["Богдан"]

    noop_patch = await client.patch(
        f"/members/{first.json()['id']}",
        json={},
        headers=auth_headers,
    )
    assert noop_patch.status_code == 200
    assert noop_patch.json()["name"] == "Аліна"

    patch_resp = await client.patch(
        f"/members/{first.json()['id']}",
        json={"role": "В.о. Голови", "telegram_url": ""},
        headers=auth_headers,
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["role"] == "В.о. Голови"
    assert patch_resp.json()["telegram_url"] is None

    del_resp = await client.delete(f"/members/{second.json()['id']}", headers=auth_headers)
    assert del_resp.status_code == 204

    missing_del = await client.delete(f"/members/{second.json()['id']}", headers=auth_headers)
    assert missing_del.status_code == 404


async def test_members_auth_and_validation(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    assert (await client.post("/members", json={})).status_code == 401
    assert (await client.patch("/members/1", json={"role": "x"})).status_code == 401
    assert (await client.delete("/members/1")).status_code == 401

    bad_photo = await client.post(
        "/members",
        json={
            "name": "Ім'я",
            "group": "ПМІ-11",
            "role": "Роль",
            "bio": "Біо",
            "photo_url": "javascript:alert(1)",
        },
        headers=auth_headers,
    )
    assert bad_photo.status_code == 422

    bad_tg = await client.post(
        "/members",
        json={
            "name": "Ім'я",
            "group": "ПМІ-11",
            "role": "Роль",
            "bio": "Біо",
            "telegram_url": "data:text/plain,abc",
        },
        headers=auth_headers,
    )
    assert bad_tg.status_code == 422

    bad_order = await client.post(
        "/members",
        json={
            "name": "Ім'я",
            "group": "ПМІ-11",
            "role": "Роль",
            "bio": "Біо",
            "display_order": 2147483648,
        },
        headers=auth_headers,
    )
    assert bad_order.status_code == 422

    created = await client.post(
        "/members",
        json={"name": "Ім'я", "group": "ПМІ-11", "role": "Роль", "bio": "Біо"},
        headers=auth_headers,
    )
    null_patch = await client.patch(
        f"/members/{created.json()['id']}",
        json={"name": None},
        headers=auth_headers,
    )
    assert null_patch.status_code == 422
    assert not null_patch.json()["detail"][0]["msg"].startswith("Value error, ")
