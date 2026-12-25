from typing import BinaryIO, Protocol

from app.domain.deliveries.entities import DeliveryInput
from app.domain.products.entities import StockEntry


class POSError(Exception):
    pass


class POSManagerProtocol(Protocol):
    async def add_stock(self, reason: str, entries: list[StockEntry]) -> None: ...


class InvoiceReaderError(Exception):
    pass


class InvoiceReaderProtocol(Protocol):
    async def read(self, document: BinaryIO) -> DeliveryInput: ...
