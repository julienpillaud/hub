from pydantic import BaseModel, ConfigDict

from tests.factories.deliveries import (
    DeliveryFactory,
    InvoiceFactory,
    SupplierReferenceFactory,
)
from tests.factories.products import PosProductFactory, ProductFactory


class Factory(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    products: ProductFactory
    pos_products: PosProductFactory
    deliveries: DeliveryFactory
    supplier_references: SupplierReferenceFactory
    invoices: InvoiceFactory
