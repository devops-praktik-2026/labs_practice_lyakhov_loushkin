import os
import time
import uuid

import httpx
import pytest

ACCOUNTS_URL = os.getenv("ACCOUNTS_URL", "http://localhost:8001")
ORDERS_URL = os.getenv("ORDERS_URL", "http://localhost:8002")


@pytest.fixture(scope="module")
def wait_services():
    """Ждём, пока оба сервиса станут доступны."""
    for url in (f"{ACCOUNTS_URL}/docs", f"{ORDERS_URL}/docs"):
        for _ in range(30):
            try:
                r = httpx.get(url, timeout=1)
                if r.status_code == 200:
                    break
            except httpx.RequestError:
                pass
            time.sleep(1)
        else:
            pytest.fail(f"Сервис не поднялся: {url}")


def test_create_order_with_real_account(wait_services):
    email = f"integration-{uuid.uuid4().hex[:8]}@example.com"

    account = httpx.post(
        f"{ACCOUNTS_URL}/accounts",
        json={
            "name": "Тест Интеграция",
            "email": email,
            "phone": "+70000000000",
        },
        timeout=5,
    )
    assert account.status_code == 201
    account_id = account.json()["id"]

    order = httpx.post(
        f"{ORDERS_URL}/orders",
        json={
            "account_id": account_id,
            "item": "Интеграционный товар",
            "quantity": 1,
        },
        timeout=5,
    )
    assert order.status_code == 201
    data = order.json()
    assert data["account_id"] == account_id
    assert data["item"] == "Интеграционный товар"
