from cleanstack import BaseEntity, EntityId
from pydantic import BaseModel, PositiveInt

from app.domain.entities import DecimalType


class SupplierReference(BaseEntity):
    supplier: str
    reference: str
    product_id: EntityId


class DeliveryLine(BaseModel):
    reference: str  # Product reference of the supplier
    name: str
    quantity: PositiveInt
    unit_price: DecimalType
    product_id: EntityId | None = None  # None: product not found yet


class DeliveryInput(BaseModel):
    supplier: str
    number: str
    lines: list[DeliveryLine]


class Delivery(BaseEntity):
    supplier: str
    number: str
    lines: list[DeliveryLine]

    def assign_products(self, supplier_references: list[SupplierReference]) -> None:
        product_ids = {}
        for supplier_reference in supplier_references:
            product_ids[supplier_reference.reference] = supplier_reference.product_id

        for line in self.lines:
            line.product_id = product_ids.get(line.reference)
