from pydantic import BaseModel, ConfigDict

from tests.factories.deliveries import InvoiceFactory, SupplierReferenceFactory
from tests.factories.products import PosProductFactory, ProductFactory


class Factory(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    products: ProductFactory
    pos_products: PosProductFactory
    supplier_references: SupplierReferenceFactory
    invoices: InvoiceFactory
