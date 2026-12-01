from fastapi import HTTPException, status


def test_create_order_returns_201(client, order_payload):
    response = client.post("/orders", json=order_payload)

    assert response.status_code == 201

    data = response.json()
    assert data["item"] == order_payload["item"]
    assert data["quantity"] == order_payload["quantity"]
    assert "id" in data
    assert "created_at" in data


def test_invalid_payload_returns_422(client):
    invalid_payload = {
        "account_id": 1,
        "item": "Тестовый товар",
        "quantity": 0,
    }

    response = client.post("/orders", json=invalid_payload)

    assert response.status_code == 422


def test_get_order_by_id_returns_200(client, order_payload):
    create_response = client.post("/orders", json=order_payload)
    order_id = create_response.json()["id"]

    response = client.get(f"/orders/{order_id}")

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == order_id
    assert data["item"] == order_payload["item"]
    assert data["quantity"] == order_payload["quantity"]


def test_get_order_by_id_returns_404(client):
    response = client.get("/orders/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Заказ 99999 не найден"


def test_get_orders_by_account_id(client, order_payload):
    client.post("/orders", json=order_payload)

    response = client.get("/orders?account_id=1")

    assert response.status_code == 200
    assert len(response.json()) >= 1

    response_empty = client.get("/orders?account_id=999")

    assert response_empty.status_code == 200
    assert response_empty.json() == []


def test_create_order_for_missing_account_returns_404(
    client, order_payload, mock_ensure_account_exists
):
    mock_ensure_account_exists.side_effect = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="account 999999 not found",
    )
    order_payload["account_id"] = 999999
    response = client.post("/orders", json=order_payload)
    assert response.status_code == 404


def test_create_order_when_accounts_unavailable_returns_503(
    client, order_payload, mock_ensure_account_exists
):
    from fastapi import HTTPException, status

    mock_ensure_account_exists.side_effect = HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Сервис клиентов не отвечает",
    )
    response = client.post("/orders", json=order_payload)
    assert response.status_code == 503
