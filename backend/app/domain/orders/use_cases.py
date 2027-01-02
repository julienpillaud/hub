from app.domain.context import ContextProtocol
from app.domain.exceptions import (
    DomainError,
    NotFoundError,
    UnprocessableContentError,
)
from app.domain.logger import logger
from app.domain.orders.entities import Order
from app.domain.sales.use_cases import create_sale


async def create_order(
    context: ContextProtocol,
    /,
    external_id: int,
    order_number: str,
    paid: bool,
) -> None:
    # Ignore an order not paid yet: another message comes with the payment
    if not paid:
        return

    order = await context.order_repository.get_by_external_id(external_id)

    # Ignore an order already sold: its sale would be created twice
    if order and order.sold:
        return

    # Save a new order first: it is still to sell if something goes wrong
    if not order:
        order = Order.create(external_id=external_id, order_number=order_number)
        await context.order_repository.save(order)

    try:
        await sell_order(context, order=order)
    except DomainError as error:
        logger.error(f"Order {order_number} still to sell: {error}")
        # Keep what was read from the online shop
        await context.order_repository.update(order)


async def sell_order(context: ContextProtocol, /, order: Order) -> None:
    # Read the order: the message does not contain its products
    online_shop_manager = await context.get_online_shop_manager()
    online_order = await online_shop_manager.get_order(order.external_id)
    if not online_order:
        raise NotFoundError(f"Order '{order.external_id}' not found")

    # Ignore an order without any product of the hub (meals)
    if not online_order.has_hub_product():
        await context.order_repository.remove(order)
        return

    order.attach_online_order(online_order)

    # The sale must match what the customer paid (discount...)
    if not online_order.has_correct_total():
        raise UnprocessableContentError(
            f"Order '{order.external_id}' has a wrong total"
        )

    await create_sale(context, online_order=online_order)

    order.mark_as_sold()
    await context.order_repository.update(order)
