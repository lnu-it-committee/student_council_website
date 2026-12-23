import httpx

from tests.helpers import ADMIN_EMAIL, MakeAdmin


async def test_admins_require_auth(client: httpx.AsyncClient) -> None:
    list_resp = await client.get("/admins")
    create_resp = await client.post(
        "/admins",
        json={"email": "new@example.com", "password": "password-123"},
    )
    delete_resp = await client.delete("/admins/1")

    assert list_resp.status_code == 401
    assert create_resp.status_code == 401
    assert delete_resp.status_code == 401


async def test_list_create_and_login_new_admin(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    create_resp = await client.post(
        "/admins",
        json={
            "email": "  New.Admin@Example.com ",
            "password": "strong-password-1",
            "full_name": "Голова пресцентру",
            "role": "press",
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["email"] == "new.admin@example.com"
    assert created["is_active"] is True
    assert "hashed_password" not in created

    list_resp = await client.get("/admins", headers=auth_headers)
    assert list_resp.status_code == 200
    emails = [item["email"] for item in list_resp.json()]
    assert emails == [ADMIN_EMAIL, "new.admin@example.com"]

    login_resp = await client.post(
        "/auth/login",
        json={"email": "new.admin@example.com", "password": "strong-password-1"},
    )
    assert login_resp.status_code == 200


async def test_create_admin_duplicate_and_validation(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    dup_resp = await client.post(
        "/admins",
        json={"email": ADMIN_EMAIL.upper(), "password": "strong-password-1"},
        headers=auth_headers,
    )
    assert dup_resp.status_code == 409

    bad_email_resp = await client.post(
        "/admins",
        json={"email": f"{'a' * 65}@example.com", "password": "strong-password-1"},
        headers=auth_headers,
    )
    assert bad_email_resp.status_code == 422

    short_pass_resp = await client.post(
        "/admins",
        json={"email": "valid@example.com", "password": "short"},
        headers=auth_headers,
    )
    assert short_pass_resp.status_code == 422
    assert "input" not in short_pass_resp.json()["detail"][0]


async def test_admins_pagination_and_delete(
    client: httpx.AsyncClient,
    admin: int,
    auth_headers: dict[str, str],
    make_admin: MakeAdmin,
) -> None:
    other_id = await make_admin("second@example.com", "second-pass-1")
    await make_admin("third@example.com", "third-pass-1")

    paged_resp = await client.get("/admins?skip=1&limit=1", headers=auth_headers)
    assert paged_resp.status_code == 200
    assert [item["id"] for item in paged_resp.json()] == [other_id]

    self_del_resp = await client.delete(f"/admins/{admin}", headers=auth_headers)
    assert self_del_resp.status_code == 400

    missing_resp = await client.delete("/admins/999999", headers=auth_headers)
    assert missing_resp.status_code == 404

    overflow_resp = await client.delete("/admins/2147483648", headers=auth_headers)
    assert overflow_resp.status_code == 422

    del_resp = await client.delete(f"/admins/{other_id}", headers=auth_headers)
    assert del_resp.status_code == 204
