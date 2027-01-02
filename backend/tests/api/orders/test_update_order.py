import datetime
import uuid

from cleanstack.mongo import MongoDocument
from fastapi import status
from fastapi.testclient import TestClient
from pymongo.synchronous.database import Database

from app.domain.orders.entities import OrderFailure, OrderStatus
from tests.factories.factory import Factory


def test_update_order_handled(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    order = factory.orders.create_one(failure=OrderFailure.WRONG_TOTAL)

    response = client.patch(f"/api/orders/{order.id}", json={"handled": True})

    assert response.status_code == status.HTTP_204_NO_CONTENT
    handled_order = database["orders"].find_one({"external_id": order.external_id})
    assert handled_order
    assert handled_order["handled_at"]
    # Nothing sent to the POS, the reason is kept
    assert handled_order["status"] == "handled"
    assert handled_order["failure"] == "wrong_total"
    assert database["pos_sales"].count_documents({}) == 0


def test_update_order_handled_twice(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    handled_at = datetime.datetime(2027, 1, 1, tzinfo=datetime.UTC)
    order = factory.orders.create_one(
        failure=OrderFailure.WRONG_TOTAL,
        status=OrderStatus.HANDLED,
        handled_at=handled_at,
    )

    response = client.patch(f"/api/orders/{order.id}", json={"handled": True})

    assert response.status_code == status.HTTP_204_NO_CONTENT
    handled_order = database["orders"].find_one({"external_id": order.external_id})
    assert handled_order
    # The first date is kept
    assert handled_order["handled_at"] == handled_at.replace(tzinfo=None)


def test_update_order_not_handled(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    order = factory.orders.create_one(
        failure=OrderFailure.WRONG_TOTAL,
        status=OrderStatus.HANDLED,
        handled_at=datetime.datetime(2027, 1, 1, tzinfo=datetime.UTC),
    )

    response = client.patch(f"/api/orders/{order.id}", json={"handled": False})

    assert response.status_code == status.HTTP_204_NO_CONTENT
    updated_order = database["orders"].find_one({"external_id": order.external_id})
    assert updated_order
    assert updated_order["status"] == "to_send"
    assert updated_order["handled_at"] is None


def test_update_order_already_sold(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    order = factory.orders.create_one(status=OrderStatus.SOLD)

    response = client.patch(f"/api/orders/{order.id}", json={"handled": True})

    assert response.status_code == status.HTTP_204_NO_CONTENT
    sold_order = database["orders"].find_one({"external_id": order.external_id})
    assert sold_order
    assert sold_order["status"] == "sold"
    assert sold_order["handled_at"] is None


def test_update_order_not_found(client: TestClient) -> None:
    response = client.patch(f"/api/orders/{uuid.uuid7()}", json={"handled": True})

    assert response.status_code == status.HTTP_404_NOT_FOUND
