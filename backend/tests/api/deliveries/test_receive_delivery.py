from cleanstack.mongo import MongoDocument
from fastapi import status
from fastapi.testclient import TestClient
from pymongo.synchronous.database import Database

from tests.factories.factory import Factory
from tests.mocks.pos_manager import FakePOSManager

STOCK = 10


def test_receive_delivery(factory: Factory, client: TestClient) -> None:
    lines_count = 3
    pos_product = factory.pos_products.create_one(stock_quantity=STOCK)
    product = factory.products.create_one(pos_id=pos_product.id)
    factory.supplier_references.create_one(
        supplier="Brasserie Fictive du Moulin",
        reference="KW33",
        product_id=product.id,
    )
    document = factory.invoices.create_one("simple.pdf")

    response = client.post("/api/deliveries", files={"file": document})

    assert response.status_code == status.HTTP_201_CREATED
    result = response.json()
    assert result["supplier"] == "Brasserie Fictive du Moulin"
    assert result["number"] == "F-2026-0142"
    assert len(result["lines"]) == lines_count
    assert result["lines"][0]["product_id"] == str(product.id)
    # Unknown references: the lines wait for a product
    assert result["lines"][1]["product_id"] is None
    assert result["lines"][2]["product_id"] is None

    assert pos_product.stock_quantity == STOCK + 24


def test_receive_delivery_crates(factory: Factory, client: TestClient) -> None:
    pos_product = factory.pos_products.create_one(stock_quantity=STOCK)
    product = factory.products.create_one(pos_id=pos_product.id)
    factory.supplier_references.create_one(
        supplier="Boissons Fictives Distribution",
        reference="10452",
        product_id=product.id,
    )
    document = factory.invoices.create_one("crates.pdf")

    response = client.post("/api/deliveries", files={"file": document})

    assert response.status_code == status.HTTP_201_CREATED
    # 3 crates of 24
    assert pos_product.stock_quantity == STOCK + 72


def test_receive_delivery_discounts(factory: Factory, client: TestClient) -> None:
    lines_count = 3
    pos_product = factory.pos_products.create_one(stock_quantity=STOCK)
    product = factory.products.create_one(pos_id=pos_product.id)
    factory.supplier_references.create_one(
        supplier="Cave Fictive des Chênes",
        reference="RH-VX-07",
        product_id=product.id,
    )
    document = factory.invoices.create_one("discounts.pdf")

    response = client.post("/api/deliveries", files={"file": document})

    assert response.status_code == status.HTTP_201_CREATED
    result = response.json()
    # The transport and the deposit are not products
    assert len(result["lines"]) == lines_count
    assert pos_product.stock_quantity == STOCK + 6


def test_receive_delivery_twice(factory: Factory, client: TestClient) -> None:
    pos_product = factory.pos_products.create_one(stock_quantity=STOCK)
    product = factory.products.create_one(pos_id=pos_product.id)
    factory.supplier_references.create_one(
        supplier="Brasserie Fictive du Moulin",
        reference="KW33",
        product_id=product.id,
    )
    document = factory.invoices.create_one("simple.pdf")
    client.post("/api/deliveries", files={"file": document})

    response = client.post("/api/deliveries", files={"file": document})

    assert response.status_code == status.HTTP_409_CONFLICT
    # Added only once
    assert pos_product.stock_quantity == STOCK + 24


def test_receive_delivery_pos_failure(
    factory: Factory,
    client: TestClient,
    fake_pos_manager: FakePOSManager,
    database: Database[MongoDocument],
) -> None:
    pos_product = factory.pos_products.create_one(stock_quantity=STOCK)
    product = factory.products.create_one(pos_id=pos_product.id)
    factory.supplier_references.create_one(
        supplier="Brasserie Fictive du Moulin",
        reference="KW33",
        product_id=product.id,
    )
    document = factory.invoices.create_one("simple.pdf")
    fake_pos_manager.unavailable = True

    response = client.post("/api/deliveries", files={"file": document})

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    # Nothing is kept: the delivery can be sent again
    assert database["deliveries"].count_documents({}) == 0


def test_receive_delivery_unreadable_invoice(client: TestClient) -> None:
    response = client.post("/api/deliveries", files={"file": b"unreadable"})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
