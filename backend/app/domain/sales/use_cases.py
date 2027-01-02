from app.domain.context import ContextProtocol
from app.domain.exceptions import NotFoundError
from app.domain.orders.entities import OnlineOrder
from app.domain.sales.entities import Sale, SaleLine


async def create_sale(context: ContextProtocol, /, online_order: OnlineOrder) -> None:
    lines = []
    for order_line in online_order.lines:
        product = await context.product_repository.get_by_online_id(
            order_line.online_product_id
        )
        # Unknown product: no partial sale,
        # create_order keeps the order to sell it later
        if not product:
            raise NotFoundError(f"Product '{order_line.online_product_id}' not found")

        line = SaleLine(
            pos_product_id=product.pos_id,
            quantity=order_line.quantity,
            price=order_line.price,
        )
        lines.append(line)

    sale = Sale(lines=lines, shipping_amount=online_order.shipping_amount)
    pos_manager = await context.get_pos_manager()
    await pos_manager.create_sale(sale)
