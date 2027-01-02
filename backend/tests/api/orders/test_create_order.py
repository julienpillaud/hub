import datetime
import uuid
from decimal import Decimal

import pytest
from cleanstack.mongo import MongoDocument
from fastapi import status
from fastapi.testclient import TestClient
from pymongo.synchronous.database import Database

from app.domain.orders.entities import OrderFailure, OrderStatus
from app.domain.sales.entities import Sale
from app.infrastructure.fake_pos.manager import FakePOSManager
from tests.factories.factory import Factory

HEADERS = {"Wizishop-Webhook-Secret": "webhook-secret"}
NOT_PAID = 0
PAID = 20

ONLINE_ID_1 = uuid.uuid7().hex
ONLINE_ID_2 = uuid.uuid7().hex
ONLINE_ID_3 = uuid.uuid7().hex
MEAL_ID = "menubagelemporter"


def test_create_order(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    lines_count = 2
    product_1 = factory.products.create_one(online_id=ONLINE_ID_1)
    product_2 = factory.products.create_one(online_id=ONLINE_ID_2)
    online_order = factory.online_orders.create_one(
        online_product_ids=[ONLINE_ID_1, ONLINE_ID_2],
    )
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    order = database["orders"].find_one({"external_id": online_order.external_id})
    assert order
    assert order["order_number"] == online_order.order_number
    assert order["status"] == "sold"
    assert order["failure"] is None
    assert order["unknown_products"] == []
    assert order["received_at"]

    assert len(order["online_order"]["lines"]) == lines_count
    assert order["online_order"]["lines"][0]["name"] == online_order.lines[0].name
    assert order["online_order"]["lines"][1]["name"] == online_order.lines[1].name
    assert order["online_order"]["total_amount"] == float(online_order.total_amount)

    assert database["pos_sales"].count_documents({}) == 1
    sale = database["pos_sales"].find_one()
    assert sale
    assert len(sale["lines"]) == lines_count
    assert sale["lines"][0]["pos_product_id"] == product_1.pos_id
    assert sale["lines"][0]["quantity"] == online_order.lines[0].quantity
    assert sale["lines"][0]["price"] == float(online_order.lines[0].price)
    assert sale["lines"][1]["pos_product_id"] == product_2.pos_id
    assert sale["lines"][1]["quantity"] == online_order.lines[1].quantity
    assert sale["lines"][1]["price"] == float(online_order.lines[1].price)
    assert sale["shipping_amount"] == float(online_order.shipping_amount)


def test_create_order_twice(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    factory.products.create_one(online_id=ONLINE_ID_1)
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID_1])
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )
    client.post("/api/orders", headers=HEADERS, json=webhook)

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    # Sold only once
    assert database["orders"].count_documents({}) == 1
    assert database["pos_sales"].count_documents({}) == 1


def test_create_order_not_paid(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    factory.products.create_one(online_id=ONLINE_ID_1)
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID_1])
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=NOT_PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert database["orders"].count_documents({}) == 0
    assert database["pos_sales"].count_documents({}) == 0


def test_create_order_unknown_products(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    factory.products.create_one(online_id=ONLINE_ID_3)
    online_order = factory.online_orders.create_one(
        online_product_ids=[ONLINE_ID_1, ONLINE_ID_2, ONLINE_ID_3],
    )
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    order = database["orders"].find_one({"external_id": online_order.external_id})
    assert order
    assert order["status"] == "to_send"
    assert order["failure"] == "unknown_products"
    assert order["unknown_products"] == [ONLINE_ID_1, ONLINE_ID_2]
    assert order["online_order"]["lines"][0]["name"] == online_order.lines[0].name
    assert order["online_order"]["lines"][1]["name"] == online_order.lines[1].name
    # No partial sale
    assert database["pos_sales"].count_documents({}) == 0


def test_create_order_meal(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    online_order = factory.online_orders.create_one(online_product_ids=[MEAL_ID])
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert database["orders"].count_documents({}) == 0
    assert database["pos_sales"].count_documents({}) == 0


def test_create_order_meal_and_hub_product(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    factory.products.create_one(online_id=ONLINE_ID_1)
    online_order = factory.online_orders.create_one(
        online_product_ids=[ONLINE_ID_1, MEAL_ID],
    )
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    order = database["orders"].find_one({"external_id": online_order.external_id})
    assert order
    assert order["status"] == "to_send"
    # No partial sale
    assert database["pos_sales"].count_documents({}) == 0


def test_create_order_still_to_sell(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID_1])
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )
    client.post("/api/orders", headers=HEADERS, json=webhook)
    # The missing product is added, then the message comes again
    factory.products.create_one(online_id=ONLINE_ID_1)

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert database["orders"].count_documents({}) == 1
    order = database["orders"].find_one({"external_id": online_order.external_id})
    assert order
    assert order["status"] == "sold"
    assert order["failure"] is None
    assert order["unknown_products"] == []
    assert database["pos_sales"].count_documents({}) == 1


def test_create_order_already_handled(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    factory.products.create_one(online_id=ONLINE_ID_1)
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID_1])
    factory.orders.create_one(
        external_id=online_order.external_id,
        failure=OrderFailure.UNKNOWN_PRODUCTS,
        status=OrderStatus.HANDLED,
        handled_at=datetime.datetime(2027, 1, 1, tzinfo=datetime.UTC),
    )
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert database["orders"].count_documents({}) == 1
    order = database["orders"].find_one({"external_id": online_order.external_id})
    assert order
    assert order["status"] == "handled"
    assert order["failure"] == "unknown_products"
    assert order["handled_at"]
    assert database["pos_sales"].count_documents({}) == 0


def test_create_order_not_found(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    webhook = factory.webhooks.create_one(
        external_id=7101,
        order_number="007200",
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    order = database["orders"].find_one({"external_id": 7101})
    assert order
    assert order["order_number"] == "007200"
    assert order["status"] == "to_send"
    assert order["failure"] == "order_not_found"
    assert order["online_order"] is None
    assert database["pos_sales"].count_documents({}) == 0


def test_create_order_discount(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    factory.products.create_one(online_id=ONLINE_ID_1)
    online_order = factory.online_orders.create_one(
        online_product_ids=[ONLINE_ID_1],
        discount_amount=Decimal(5),
    )
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    order = database["orders"].find_one({"external_id": online_order.external_id})
    assert order
    assert order["status"] == "sold"
    assert order["failure"] is None
    sale = database["pos_sales"].find_one()
    assert sale
    assert sale["discount_amount"] == float(online_order.discount_amount)


def test_create_order_wrong_total(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    factory.products.create_one(online_id=ONLINE_ID_1)
    online_order = factory.online_orders.create_one(
        online_product_ids=[ONLINE_ID_1],
        total_amount=0,
    )
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    order = database["orders"].find_one({"external_id": online_order.external_id})
    assert order
    assert order["status"] == "to_send"
    assert order["failure"] == "wrong_total"
    assert database["pos_sales"].count_documents({}) == 0


def test_create_order_unexpected_error(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID_1])
    # The online shop gives an order that cannot be read
    database["online_orders"].update_one(
        {"external_id": online_order.external_id},
        {"$set": {"lines": None}},
    )
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    order = database["orders"].find_one({"external_id": online_order.external_id})
    assert order
    assert order["order_number"] == online_order.order_number
    assert order["status"] == "to_send"
    assert order["failure"] == "unexpected_error"
    assert database["pos_sales"].count_documents({}) == 0


def test_create_order_unexpected_pos_error(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def create_sale(self: FakePOSManager, sale: Sale) -> None:
        raise RuntimeError("Unexpected error")

    monkeypatch.setattr(FakePOSManager, "create_sale", create_sale)
    factory.products.create_one(online_id=ONLINE_ID_1)
    online_order = factory.online_orders.create_one(online_product_ids=[ONLINE_ID_1])
    webhook = factory.webhooks.create_one(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status_code=PAID,
    )

    response = client.post("/api/orders", headers=HEADERS, json=webhook)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    order = database["orders"].find_one({"external_id": online_order.external_id})
    assert order
    assert order["status"] == "to_send"
    assert order["failure"] == "unexpected_error"
    # The products and the amount are kept
    assert order["online_order"]["lines"][0]["name"] == online_order.lines[0].name
    assert order["online_order"]["total_amount"] == float(online_order.total_amount)


def test_create_order_invalid_secret(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    webhook = factory.webhooks.create_one(
        external_id=7101,
        order_number="007200",
        status_code=PAID,
    )

    response = client.post(
        "/api/orders",
        headers={"Wizishop-Webhook-Secret": "invalid"},
        json=webhook,
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert database["orders"].count_documents({}) == 0
