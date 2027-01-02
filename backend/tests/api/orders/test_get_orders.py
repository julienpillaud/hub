import uuid

from fastapi import status
from fastapi.testclient import TestClient

from app.domain.orders.entities import OrderFailure
from tests.factories.factory import Factory

ONLINE_ID = uuid.uuid7().hex


def test_get_orders(factory: Factory, client: TestClient) -> None:
    orders_count = 2
    order_1 = factory.orders.create_one(sold=True)
    order_2 = factory.orders.create_one(sold=False)

    response = client.get("/api/orders")

    assert response.status_code == status.HTTP_200_OK
    result = response.json()
    assert len(result) == orders_count
    # Oldest first
    assert result[0]["id"] == str(order_1.id)
    assert result[1]["id"] == str(order_2.id)


def test_get_orders_to_sell(factory: Factory, client: TestClient) -> None:
    order = factory.orders.create_one(
        sold=False,
        online_product_ids=[ONLINE_ID],
        failure=OrderFailure.UNKNOWN_PRODUCTS,
        unknown_products=[ONLINE_ID],
    )
    factory.orders.create_one(sold=True)

    response = client.get("/api/orders", params={"sold": False})

    assert response.status_code == status.HTTP_200_OK
    result = response.json()
    assert len(result) == 1
    assert result[0]["id"] == str(order.id)
    assert result[0]["order_number"] == order.order_number
    assert result[0]["sold"] is False
    assert result[0]["received_at"]
    assert result[0]["failure"] == "unknown_products"
    assert result[0]["unknown_products"] == [ONLINE_ID]

    assert order.online_order
    online_order = result[0]["online_order"]
    assert online_order["total_amount"] == float(order.online_order.total_amount)
    assert online_order["shipping_amount"] == float(order.online_order.shipping_amount)
    assert len(online_order["lines"]) == 1
    assert online_order["lines"][0]["online_product_id"] == ONLINE_ID
    assert online_order["lines"][0]["name"] == order.online_order.lines[0].name
