import logging

import httpx
import pytest

from services import telegram_notify


async def test_feedback_submit_list_patch_delete(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent_messages: list[str] = []

    async def fake_notify(text: str) -> None:
        sent_messages.append(text)

    monkeypatch.setattr("routers.feedback.notify_telegram", fake_notify)

    submit_resp = await client.post(
        "/feedback",
        json={
            "student_name": "   ",
            "contact_info": "@student",
            "subject": "Розклад",
            "message": "Питання щодо пар",
        },
    )
    assert submit_resp.status_code == 201
    created = submit_resp.json()
    assert created["student_name"] is None
    assert created["is_resolved"] is False
    assert len(sent_messages) == 1
    assert "Анонім" in sent_messages[0]

    unauth_list = await client.get("/feedback")
    assert unauth_list.status_code == 401

    list_resp = await client.get("/feedback", headers=auth_headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    patch_resp = await client.patch(
        f"/feedback/{created['id']}",
        json={"is_resolved": True},
        headers=auth_headers,
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["is_resolved"] is True

    missing_patch = await client.patch(
        "/feedback/999999",
        json={"is_resolved": True},
        headers=auth_headers,
    )
    assert missing_patch.status_code == 404

    del_resp = await client.delete(f"/feedback/{created['id']}", headers=auth_headers)
    assert del_resp.status_code == 204

    missing_del = await client.delete(f"/feedback/{created['id']}", headers=auth_headers)
    assert missing_del.status_code == 404


async def test_feedback_null_byte_rejection(client: httpx.AsyncClient) -> None:
    null_resp = await client.post(
        "/feedback",
        json={
            "student_name": "Іван",
            "contact_info": "@ivan",
            "subject": "Тема\x00",
            "message": "Текст",
        },
    )
    assert null_resp.status_code == 422


async def test_feedback_rate_limit(client: httpx.AsyncClient) -> None:
    for index in range(5):
        ok_resp = await client.post(
            "/feedback",
            json={
                "contact_info": "@ivan",
                "subject": f"Тема {index}",
                "message": "Текст",
            },
        )
        assert ok_resp.status_code == 201

    limited_resp = await client.post(
        "/feedback",
        json={
            "contact_info": "@ivan",
            "subject": "Тема 6",
            "message": "Текст",
        },
    )
    assert limited_resp.status_code == 429
    assert "retry-after" in limited_resp.headers


def test_truncate_telegram_message() -> None:
    exact = "a" * 4096
    assert telegram_notify.truncate_telegram_message(exact) == exact

    over = "a" * 5000
    truncated = telegram_notify.truncate_telegram_message(over)
    assert len(truncated) == 4096
    assert truncated.endswith("...")


async def test_notify_telegram_handles_error_without_leaking_token(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    secret_token = "123456:SUPER_SECRET_BOT_TOKEN"
    monkeypatch.setattr(telegram_notify.settings, "TELEGRAM_BOT_TOKEN", secret_token)
    monkeypatch.setattr(telegram_notify.settings, "TELEGRAM_ADMIN_CHAT_ID", "99999")

    captured_payload: dict[str, object] = {}

    class FakeResponse:
        is_success = False
        status_code = 400

    class FakeAsyncClient:
        def __init__(self, **_kwargs: object) -> None:
            pass

        async def __aenter__(self) -> "FakeAsyncClient":
            return self

        async def __aexit__(self, *_args: object) -> None:
            pass

        async def post(self, _url: str, *, json: dict[str, object]) -> FakeResponse:
            captured_payload.update(json)
            return FakeResponse()

    monkeypatch.setattr(telegram_notify.httpx, "AsyncClient", FakeAsyncClient)

    with caplog.at_level(logging.WARNING):
        await telegram_notify.notify_telegram("x" * 4500)

    assert len(str(captured_payload["text"])) == 4096
    assert "400" in caplog.text
    assert secret_token not in caplog.text
