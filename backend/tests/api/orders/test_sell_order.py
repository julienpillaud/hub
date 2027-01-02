import datetime
import uuid

from cleanstack.mongo import MongoDocument
from fastapi import status
from fastapi.testclient import TestClient
from pymongo.synchronous.database import Database

from app.domain.orders.entities import OrderFailure, OrderStatus
from tests.factories.factory import Factory

ONLINE_ID = uuid.uuid7().hex
MEAL_ID = "menubagelemporter"


def test_sell_order(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    product = factory.products.create_one(online_id=ONLINE_ID)
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID])
    order = factory.orders.create_one(
        external_id=online_order.external_id,
        failure=OrderFailure.UNKNOWN_PRODUCTS,
        unknown_products=[ONLINE_ID],
    )

    response = client.post(f"/api/orders/{order.id}/sales")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    sold_order = database["orders"].find_one({"external_id": order.external_id})
    assert sold_order
    assert sold_order["status"] == "sold"
    assert sold_order["failure"] is None
    assert sold_order["unknown_products"] == []

    assert database["pos_sales"].count_documents({}) == 1
    sale = database["pos_sales"].find_one()
    assert sale
    assert len(sale["lines"]) == 1
    assert sale["lines"][0]["pos_product_id"] == product.pos_id


def test_sell_order_still_to_sell(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID])
    order = factory.orders.create_one(
        external_id=online_order.external_id,
        failure=OrderFailure.ONLINE_SHOP_UNAVAILABLE,
    )

    response = client.post(f"/api/orders/{order.id}/sales")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    failed_order = database["orders"].find_one({"external_id": order.external_id})
    assert failed_order
    assert failed_order["status"] == "to_send"
    # The new failure replaces the old one
    assert failed_order["failure"] == "unknown_products"
    assert failed_order["unknown_products"] == [ONLINE_ID]
    assert database["pos_sales"].count_documents({}) == 0


def test_sell_order_meal(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    online_order = factory.online_orders.create_one(online_product_ids=[MEAL_ID])
    order = factory.orders.create_one(
        external_id=online_order.external_id,
        failure=OrderFailure.ONLINE_SHOP_UNAVAILABLE,
    )

    response = client.post(f"/api/orders/{order.id}/sales")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert database["orders"].count_documents({}) == 0
    assert database["pos_sales"].count_documents({}) == 0


def test_sell_order_already_sold(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    factory.products.create_one(online_id=ONLINE_ID)
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID])
    order = factory.orders.create_one(
        external_id=online_order.external_id, status=OrderStatus.SOLD
    )

    response = client.post(f"/api/orders/{order.id}/sales")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    # Not sold again
    assert database["pos_sales"].count_documents({}) == 0


def test_sell_order_already_handled(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    factory.products.create_one(online_id=ONLINE_ID)
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID])
    order = factory.orders.create_one(
        external_id=online_order.external_id,
        failure=OrderFailure.POS_UNAVAILABLE,
        status=OrderStatus.HANDLED,
        handled_at=datetime.datetime(2027, 1, 1, tzinfo=datetime.UTC),
    )

    response = client.post(f"/api/orders/{order.id}/sales")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert database["pos_sales"].count_documents({}) == 0


def test_sell_order_not_found(client: TestClient) -> None:
    response = client.post(f"/api/orders/{uuid.uuid7()}/sales")

    assert response.status_code == status.HTTP_404_NOT_FOUND
