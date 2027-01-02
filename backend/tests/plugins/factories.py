import pytest
from cleanstack.mongo import MongoDocument
from pymongo.synchronous.database import Database

from tests.factories.deliveries import (
    DeliveryFactory,
    InvoiceFactory,
    SupplierReferenceFactory,
)
from tests.factories.factory import Factory
from tests.factories.orders import OnlineOrderFactory, OrderFactory, WebhookFactory
from tests.factories.products import PosProductFactory, ProductFactory


@pytest.fixture
def factory(
    database: Database[MongoDocument],
) -> Factory:
    return Factory(
        products=ProductFactory(database=database),
        pos_products=PosProductFactory(database=database),
        deliveries=DeliveryFactory(database=database),
        supplier_references=SupplierReferenceFactory(database=database),
        invoices=InvoiceFactory(),
        orders=OrderFactory(database=database),
        online_orders=OnlineOrderFactory(database=database),
        webhooks=WebhookFactory(),
    )
