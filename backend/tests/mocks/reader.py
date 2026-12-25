from typing import BinaryIO

from app.domain.deliveries.entities import DeliveryInput
from app.domain.protocols import InvoiceReaderError, InvoiceReaderProtocol


class FakeInvoiceReader(InvoiceReaderProtocol):
    def __init__(self) -> None:
        # The invoices it can read, any other one is unreadable
        self.invoices: dict[bytes, DeliveryInput] = {}

    def reset(self) -> None:
        self.invoices.clear()

    async def read(self, document: BinaryIO) -> DeliveryInput:
        invoice = self.invoices.get(document.read())
        if invoice is None:
            raise InvoiceReaderError("Unreadable invoice")
        # A copy: the use case changes the lines
        return invoice.model_copy(deep=True)

    def add_invoice(self, document: bytes, invoice: DeliveryInput) -> None:
        self.invoices[document] = invoice
