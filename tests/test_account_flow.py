import os
import tempfile

os.environ["DATABASE_URL"] = "sqlite:///" + tempfile.NamedTemporaryFile(suffix=".db", delete=False).name

from fastapi.testclient import TestClient

from app.db.base import Base
from app.db.session import engine
from app.main import app


Base.metadata.create_all(bind=engine)
client = TestClient(app)


def test_account_recharge_hold_settle_and_release_flow():
    user = {"user_id": "u_test", "nickname": "test"}
    assert client.post("/internal/users", json=user).status_code == 200

    summary = client.get("/internal/users/u_test/account-summary").json()
    assert summary["token_balance"] == 300000
    assert summary["has_recharged"] is False

    recharge = client.post(
        "/internal/recharge/orders",
        json={"user_id": "u_test", "amount_yuan": 10, "payment_channel": "mock"},
    ).json()
    assert recharge["token_amount"] == 1000000
    assert recharge["has_recharged"] is True

    hold = client.post(
        "/internal/billing/token-holds",
        json={
            "user_id": "u_test",
            "biz_type": "moments_album_generation",
            "biz_task_id": "gen_001",
            "estimated_tokens": 220000,
            "max_frozen_tokens": 300000,
        },
    ).json()
    assert hold["status"] == "frozen"

    duplicate = client.post(
        "/internal/billing/token-holds",
        json={
            "user_id": "u_test",
            "biz_type": "moments_album_generation",
            "biz_task_id": "gen_001",
            "estimated_tokens": 220000,
            "max_frozen_tokens": 300000,
        },
    ).json()
    assert duplicate["hold_id"] == hold["hold_id"]

    settled = client.post(
        f"/internal/billing/token-holds/{hold['hold_id']}/settle",
        json={"actual_consumed_tokens": 186420, "cost_items": []},
    ).json()
    assert settled["status"] == "settled"
    assert settled["released_tokens"] == 33580

    failed_hold = client.post(
        "/internal/billing/token-holds",
        json={
            "user_id": "u_test",
            "biz_type": "moments_album_generation",
            "biz_task_id": "gen_002",
            "estimated_tokens": 50000,
            "max_frozen_tokens": 50000,
        },
    ).json()
    released = client.post(f"/internal/billing/token-holds/{failed_hold['hold_id']}/release").json()
    assert released["status"] == "released"


def test_smart_generation_requires_auto_charge_agreement():
    client.post("/internal/users", json={"user_id": "u_settings"})
    response = client.put(
        "/internal/users/u_settings/smart-generation-settings",
        json={"smart_generation_enabled": True},
    )
    assert response.status_code == 400

    response = client.put(
        "/internal/users/u_settings/smart-generation-settings",
        json={"smart_generation_enabled": True, "auto_charge_agreed": True},
    )
    assert response.status_code == 200
    assert response.json()["smart_generation_enabled"] == 1
