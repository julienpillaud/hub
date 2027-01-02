from cleanstack import EntityId

from app.domain.context import ContextProtocol
from app.domain.exceptions import NotFoundError
from app.domain.logger import logger
from app.domain.orders.entities import Order, OrderFailure, OrderStatus, OrderUpdate
from app.domain.orders.pos import save_failure, send_to_pos


async def get_orders(
    context: ContextProtocol,
    /,
    status: OrderStatus | None,
) -> list[Order]:
    return await context.order_repository.get_all(status=status)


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

    # Save a new order first: it is still to sell if something goes wrong
    if not order:
        order = Order.create(external_id=external_id, order_number=order_number)
        await context.order_repository.save(order)

    # Keep the order, whatever goes wrong: nobody would know about it otherwise
    try:
        await send_to_pos(context, order=order)
    except Exception:
        logger.exception(f"Order {order.order_number}: unexpected error")
        await save_failure(
            context,
            order=order,
            failure=OrderFailure.UNEXPECTED_ERROR,
        )


async def sell_order(context: ContextProtocol, /, order_id: EntityId) -> None:
    order = await context.order_repository.get_by_id(order_id)
    if not order:
        raise NotFoundError(f"Order '{order_id}' not found")

    await send_to_pos(context, order=order)


async def update_order(
    context: ContextProtocol,
    /,
    order_id: EntityId,
    data: OrderUpdate,
) -> None:
    order = await context.order_repository.get_by_id(order_id)
    if not order:
        raise NotFoundError(f"Order '{order_id}' not found")

    # Ignore an order already sold: there is nothing to handle
    if order.status == OrderStatus.SOLD:
        return

    order.set_handled(data.handled)
    await context.order_repository.update(order)
