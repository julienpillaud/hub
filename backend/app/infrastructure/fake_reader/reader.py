from typing import BinaryIO

from pydantic import ValidationError

from app.domain.deliveries.entities import Invoice
from app.domain.protocols import InvoiceReaderError, InvoiceReaderProtocol


class FakeInvoiceReader(InvoiceReaderProtocol):
    # The document is the JSON of the invoice, not a PDF
    async def read(self, document: BinaryIO) -> Invoice:
        try:
            return Invoice.model_validate_json(document.read())
        except ValidationError as error:
            raise InvoiceReaderError("Unreadable invoice") from error
