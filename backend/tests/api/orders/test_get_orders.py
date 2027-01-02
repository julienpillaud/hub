import datetime
import uuid

from fastapi import status
from fastapi.testclient import TestClient

from app.domain.orders.entities import OrderFailure, OrderStatus
from tests.factories.factory import Factory

ONLINE_ID = uuid.uuid7().hex


def test_get_orders(factory: Factory, client: TestClient) -> None:
    orders_count = 2
    order_1 = factory.orders.create_one(status=OrderStatus.SOLD)
    order_2 = factory.orders.create_one(status=OrderStatus.TO_SEND)

    response = client.get("/api/orders")

    assert response.status_code == status.HTTP_200_OK
    result = response.json()
    assert len(result) == orders_count
    # Oldest first
    assert result[0]["id"] == str(order_1.id)
    assert result[1]["id"] == str(order_2.id)


def test_get_orders_to_send(factory: Factory, client: TestClient) -> None:
    order = factory.orders.create_one(
        status=OrderStatus.TO_SEND,
        online_product_ids=[ONLINE_ID],
        failure=OrderFailure.UNKNOWN_PRODUCTS,
        unknown_products=[ONLINE_ID],
    )
    factory.orders.create_one(status=OrderStatus.SOLD)
    factory.orders.create_one(status=OrderStatus.HANDLED)

    response = client.get("/api/orders", params={"order_status": "to_send"})

    assert response.status_code == status.HTTP_200_OK
    result = response.json()
    assert len(result) == 1
    assert result[0]["id"] == str(order.id)
    assert result[0]["order_number"] == order.order_number
    assert result[0]["status"] == "to_send"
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


def test_get_orders_handled(factory: Factory, client: TestClient) -> None:
    orders_count = 2
    order_1 = factory.orders.create_one(
        status=OrderStatus.HANDLED,
        failure=OrderFailure.UNKNOWN_PRODUCTS,
        handled_at=datetime.datetime(2027, 1, 2, tzinfo=datetime.UTC),
    )
    order_2 = factory.orders.create_one(
        status=OrderStatus.HANDLED,
        failure=OrderFailure.WRONG_TOTAL,
        handled_at=datetime.datetime(2027, 1, 1, tzinfo=datetime.UTC),
    )
    factory.orders.create_one(status=OrderStatus.TO_SEND)
    factory.orders.create_one(status=OrderStatus.SOLD)

    response = client.get("/api/orders", params={"order_status": "handled"})

    assert response.status_code == status.HTTP_200_OK
    result = response.json()
    assert len(result) == orders_count
    # Last handled first
    assert result[0]["id"] == str(order_1.id)
    assert result[0]["status"] == "handled"
    assert result[0]["failure"] == "unknown_products"
    assert result[0]["handled_at"] == "2027-01-02T00:00:00Z"
    assert result[1]["id"] == str(order_2.id)
