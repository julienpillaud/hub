import uuid
from typing import NamedTuple

from cleanstack import BaseEntity, EntityId
from pydantic import BaseModel, PositiveInt

from app.domain.entities import DecimalType


class SupplierReference(BaseEntity):
    supplier: str
    reference: str
    product_id: EntityId


class SupplierCatalog(NamedTuple):
    references: list[SupplierReference]

    def find_product_id(self, reference: str) -> EntityId | None:
        for supplier_reference in self.references:
            if supplier_reference.reference == reference:
                return supplier_reference.product_id

        return None


class InvoiceLine(BaseModel):
    reference: str  # Product reference of the supplier
    name: str
    quantity: PositiveInt
    price: DecimalType


class Invoice(BaseModel):
    supplier: str
    invoice_number: str
    lines: list[InvoiceLine]


class DeliveryLine(InvoiceLine):
    product_id: EntityId | None  # None: unknown reference


class Delivery(BaseEntity):
    supplier: str
    invoice_number: str
    lines: list[DeliveryLine]

    @classmethod
    def from_invoice(cls, invoice: Invoice, catalog: SupplierCatalog) -> Delivery:
        lines = []
        for invoice_line in invoice.lines:
            line = DeliveryLine(
                reference=invoice_line.reference,
                name=invoice_line.name,
                quantity=invoice_line.quantity,
                price=invoice_line.price,
                product_id=catalog.find_product_id(invoice_line.reference),
            )
            lines.append(line)

        return cls(
            id=uuid.uuid7(),
            supplier=invoice.supplier,
            invoice_number=invoice.invoice_number,
            lines=lines,
        )
