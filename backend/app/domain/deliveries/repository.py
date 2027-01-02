from typing import Protocol

from app.domain.deliveries.entities import Delivery, SupplierReference


class DeliveryRepositoryProtocol(Protocol):
    async def get_all(self, waiting: bool) -> list[Delivery]: ...

    async def get_by_invoice_number(
        self, supplier: str, invoice_number: str
    ) -> Delivery | None: ...

    async def save(self, entity: Delivery, /) -> None: ...


class SupplierReferenceRepositoryProtocol(Protocol):
    async def get_by_supplier(self, supplier: str, /) -> list[SupplierReference]: ...
