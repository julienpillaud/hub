from fastapi import status
from fastapi.testclient import TestClient

from tests.factories.factory import Factory


def test_get_deliveries(factory: Factory, client: TestClient) -> None:
    deliveries_count = 2
    product = factory.products.create_one()
    waiting = factory.deliveries.create_one(product_ids=[product.id, None])
    complete = factory.deliveries.create_one(product_ids=[product.id])

    response = client.get("/api/deliveries")

    assert response.status_code == status.HTTP_200_OK
    result = response.json()
    assert len(result) == deliveries_count
    # Oldest first
    assert result[0]["id"] == str(waiting.id)
    assert result[1]["id"] == str(complete.id)


def test_get_deliveries_waiting(factory: Factory, client: TestClient) -> None:
    product = factory.products.create_one()
    waiting = factory.deliveries.create_one(product_ids=[product.id, None])
    # Every line has a product: nothing to do
    factory.deliveries.create_one(product_ids=[product.id])

    response = client.get("/api/deliveries", params={"waiting": True})

    assert response.status_code == status.HTTP_200_OK
    result = response.json()
    assert len(result) == 1
    assert result[0]["id"] == str(waiting.id)
    assert result[0]["lines"][0]["product_id"] == str(product.id)
    assert result[0]["lines"][1]["product_id"] is None
