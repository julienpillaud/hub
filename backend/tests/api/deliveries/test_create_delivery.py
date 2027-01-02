from cleanstack.mongo import MongoDocument
from fastapi import status
from fastapi.testclient import TestClient
from pymongo.synchronous.database import Database

from tests.factories.factory import Factory

STOCK = 10


def test_create_delivery(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    lines_count = 3
    pos_product = factory.pos_products.create_one(stock_quantity=STOCK)
    product = factory.products.create_one(pos_id=pos_product.id)
    factory.supplier_references.create_one(
        supplier="Brasserie Fictive du Moulin",
        reference="KW33",
        product_id=product.id,
    )
    document = factory.invoices.create_one("simple.json")

    response = client.post("/api/deliveries", files={"file": document})

    assert response.status_code == status.HTTP_201_CREATED
    result = response.json()
    assert result["supplier"] == "Brasserie Fictive du Moulin"
    assert result["invoice_number"] == "F-2026-0142"
    assert len(result["lines"]) == lines_count
    assert result["lines"][0]["product_id"] == str(product.id)
    # Unknown references: the lines wait for a product
    assert result["lines"][1]["product_id"] is None
    assert result["lines"][2]["product_id"] is None

    stock = database["pos_products"].find_one({"id": pos_product.id})
    assert stock
    assert stock["stock_quantity"] == STOCK + 24


def test_create_delivery_crates(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    pos_product = factory.pos_products.create_one(stock_quantity=STOCK)
    product = factory.products.create_one(pos_id=pos_product.id)
    factory.supplier_references.create_one(
        supplier="Boissons Fictives Distribution",
        reference="10452",
        product_id=product.id,
    )
    document = factory.invoices.create_one("crates.json")

    response = client.post("/api/deliveries", files={"file": document})

    assert response.status_code == status.HTTP_201_CREATED
    # 3 crates of 24
    stock = database["pos_products"].find_one({"id": pos_product.id})
    assert stock
    assert stock["stock_quantity"] == STOCK + 72


def test_create_delivery_discounts(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    lines_count = 3
    pos_product = factory.pos_products.create_one(stock_quantity=STOCK)
    product = factory.products.create_one(pos_id=pos_product.id)
    factory.supplier_references.create_one(
        supplier="Cave Fictive des Chênes",
        reference="RH-VX-07",
        product_id=product.id,
    )
    document = factory.invoices.create_one("discounts.json")

    response = client.post("/api/deliveries", files={"file": document})

    assert response.status_code == status.HTTP_201_CREATED
    result = response.json()
    # The transport and the deposit are not products
    assert len(result["lines"]) == lines_count
    stock = database["pos_products"].find_one({"id": pos_product.id})
    assert stock
    assert stock["stock_quantity"] == STOCK + 6


def test_create_delivery_twice(
    factory: Factory,
    client: TestClient,
    database: Database[MongoDocument],
) -> None:
    pos_product = factory.pos_products.create_one(stock_quantity=STOCK)
    product = factory.products.create_one(pos_id=pos_product.id)
    factory.supplier_references.create_one(
        supplier="Brasserie Fictive du Moulin",
        reference="KW33",
        product_id=product.id,
    )
    document = factory.invoices.create_one("simple.json")
    client.post("/api/deliveries", files={"file": document})

    response = client.post("/api/deliveries", files={"file": document})

    assert response.status_code == status.HTTP_409_CONFLICT
    # Added only once
    stock = database["pos_products"].find_one({"id": pos_product.id})
    assert stock
    assert stock["stock_quantity"] == STOCK + 24


def test_create_delivery_unreadable_invoice(client: TestClient) -> None:
    response = client.post("/api/deliveries", files={"file": b"unreadable"})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
