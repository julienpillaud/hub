import uuid
from typing import BinaryIO

from app.domain.context import ContextProtocol
from app.domain.deliveries.entities import Delivery
from app.domain.exceptions import (
    ConflictError,
    ServiceUnavailableError,
    UnprocessableContentError,
)
from app.domain.products.entities import StockEntry
from app.domain.protocols import InvoiceReaderError, POSError


async def receive_delivery(
    context: ContextProtocol,
    /,
    document: BinaryIO,
) -> Delivery:
    # Read the supplier, the number and the lines of the invoice
    try:
        data = await context.invoice_reader.read(document)
    except InvoiceReaderError as error:
        raise UnprocessableContentError(
            f"Failed to read the invoice: {error}"
        ) from error

    # Refuse a delivery already received: its stock would be added twice
    existing = await context.delivery_repository.get_by_number(
        supplier=data.supplier,
        number=data.number,
    )
    if existing:
        raise ConflictError(f"Delivery {data.number} already received")

    delivery = Delivery(
        id=uuid.uuid7(),
        supplier=data.supplier,
        number=data.number,
        lines=data.lines,
    )

    # Assign its product to each line, from the references of this supplier
    supplier_references = await context.supplier_reference_repository.get_by_supplier(
        delivery.supplier
    )
    delivery.assign_products(supplier_references)

    # Save before calling the POS: if the POS fails, the transaction is
    # rolled back and the delivery can be sent again
    await context.delivery_repository.save(delivery)

    # The POS knows the products by their pos_id
    product_ids = [line.product_id for line in delivery.lines if line.product_id]
    products = await context.product_repository.get_by_ids(product_ids)
    pos_ids = {product.id: product.pos_id for product in products}

    # Prepare the stock to add, only for the lines with a product
    entries = []
    for line in delivery.lines:
        # Product not found yet: the line waits in the saved delivery
        if line.product_id is None:
            continue

        entry = StockEntry(pos_id=pos_ids[line.product_id], quantity=line.quantity)
        entries.append(entry)

    # No line with a product: nothing to send to the POS
    if not entries:
        return delivery

    # Add the stock of the whole delivery in one operation
    try:
        manager = await context.get_pos_manager()
        await manager.add_stock(reason=f"Livraison {delivery.number}", entries=entries)
    except POSError as error:
        raise ServiceUnavailableError(f"Failed to add the stock: {error}") from error

    return delivery
