from typing import BinaryIO

from app.domain.context import ContextProtocol
from app.domain.deliveries.entities import Delivery, SupplierCatalog
from app.domain.exceptions import ConflictError, NotFoundError
from app.domain.products.entities import StockEntry


async def get_deliveries(context: ContextProtocol, /, waiting: bool) -> list[Delivery]:
    return await context.delivery_repository.get_all(waiting=waiting)


async def create_delivery(context: ContextProtocol, /, document: BinaryIO) -> Delivery:
    # Read the supplier, the number and the lines of the invoice
    invoice = await context.invoice_reader.read(document)

    # Refuse a delivery already received: its stock would be added twice
    existing = await context.delivery_repository.get_by_invoice_number(
        supplier=invoice.supplier,
        invoice_number=invoice.invoice_number,
    )
    if existing:
        raise ConflictError(f"Delivery {invoice.invoice_number} already received")

    # Create the delivery, with the product of each known reference
    supplier_references = await context.supplier_reference_repository.get_by_supplier(
        invoice.supplier
    )
    catalog = SupplierCatalog(references=supplier_references)
    delivery = Delivery.from_invoice(invoice=invoice, catalog=catalog)

    # Save first: a save can be rolled back, stock added in the POS cannot
    await context.delivery_repository.save(delivery)

    # Prepare the stock to add, only for the lines with a product
    entries = []
    for line in delivery.lines:
        # Unknown reference: the line waits in the saved delivery
        if line.product_id is None:
            continue

        product = await context.product_repository.get_by_id(line.product_id)
        if not product:
            raise NotFoundError(f"Product '{line.product_id}' not found")

        entry = StockEntry(pos_product_id=product.pos_id, quantity=line.quantity)
        entries.append(entry)

    # No line with a product: nothing to send to the POS
    if not entries:
        return delivery

    # Add the stock of the whole delivery in one operation
    pos_manager = await context.get_pos_manager()
    await pos_manager.add_stock(
        reason=f"Livraison {delivery.invoice_number}",
        entries=entries,
    )

    return delivery
