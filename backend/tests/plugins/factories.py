import pytest
from cleanstack.mongo import MongoDocument
from pymongo.synchronous.database import Database

from tests.factories.deliveries import (
    DeliveryFactory,
    InvoiceFactory,
    SupplierReferenceFactory,
)
from tests.factories.factory import Factory
from tests.factories.products import PosProductFactory, ProductFactory
from tests.mocks.pos_manager import FakePOSManager
from tests.mocks.reader import FakeInvoiceReader


@pytest.fixture
def factory(
    database: Database[MongoDocument],
    fake_pos_manager: FakePOSManager,
    fake_invoice_reader: FakeInvoiceReader,
) -> Factory:
    return Factory(
        products=ProductFactory(database=database),
        pos_products=PosProductFactory(pos_manager=fake_pos_manager),
        deliveries=DeliveryFactory(database=database),
        supplier_references=SupplierReferenceFactory(database=database),
        invoices=InvoiceFactory(invoice_reader=fake_invoice_reader),
    )
