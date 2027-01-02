import uuid

from app.domain.context import ContextProtocol
from app.domain.exceptions import NotFoundError
from app.domain.orders.entities import Order
from app.domain.sales.use_cases import create_sale


async def create_order(context: ContextProtocol, /, external_id: int) -> None:
    # Ignore an order already sold: its sale would be created twice
    existing = await context.order_repository.get_by_external_id(external_id)
    if existing and existing.sold:
        return

    # Read the order: the message does not contain its products
    online_shop_manager = await context.get_online_shop_manager()
    online_order = await online_shop_manager.get_order(external_id)
    if not online_order:
        raise NotFoundError(f"Order '{external_id}' not found")

    # Save first: a save can be rolled back, a sale created in the POS cannot
    order = Order(
        id=uuid.uuid7(),
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        sold=True,
    )
    await context.order_repository.save(order)

    await create_sale(context, online_order=online_order)
