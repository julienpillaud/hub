from typing import Protocol

from app.domain.deliveries.repository import (
    DeliveryRepositoryProtocol,
    SupplierReferenceRepositoryProtocol,
)
from app.domain.orders.repository import OrderRepositoryProtocol
from app.domain.products.repository import ProductRepositoryProtocol
from app.domain.protocols import (
    InvoiceReaderProtocol,
    OnlineShopManagerProtocol,
    POSManagerProtocol,
)


class ContextProtocol(Protocol):
    @property
    def product_repository(self) -> ProductRepositoryProtocol: ...

    @property
    def delivery_repository(self) -> DeliveryRepositoryProtocol: ...

    @property
    def supplier_reference_repository(self) -> SupplierReferenceRepositoryProtocol: ...

    @property
    def order_repository(self) -> OrderRepositoryProtocol: ...

    @property
    def invoice_reader(self) -> InvoiceReaderProtocol: ...

    async def get_pos_manager(self) -> POSManagerProtocol: ...

    async def get_online_shop_manager(self) -> OnlineShopManagerProtocol: ...
