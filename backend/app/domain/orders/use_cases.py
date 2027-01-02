from collections.abc import Sequence

from cleanstack import EntityId

from app.domain.context import ContextProtocol
from app.domain.exceptions import NotFoundError
from app.domain.logger import logger
from app.domain.orders.entities import Order, OrderFailure
from app.domain.protocols import OnlineShopError, POSError
from app.domain.sales.entities import Sale, SaleLine


async def get_orders(context: ContextProtocol, /, sold: bool | None) -> list[Order]:
    return await context.order_repository.get_all(sold=sold)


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


async def send_to_pos(context: ContextProtocol, /, order: Order) -> None:
    # Ignore an order already sold: its sale would be created twice
    if order.sold:
        return

    # Read the online order: the message does not contain its products
    try:
        online_shop_manager = await context.get_online_shop_manager()
        online_order = await online_shop_manager.get_order(order.external_id)
    except OnlineShopError:
        await save_failure(
            context,
            order=order,
            failure=OrderFailure.ONLINE_SHOP_UNAVAILABLE,
        )
        return

    if not online_order:
        await save_failure(context, order=order, failure=OrderFailure.ORDER_NOT_FOUND)
        return

    # Ignore an order without any product of the hub (meals)
    if not online_order.has_hub_product():
        await context.order_repository.remove(order)
        return

    order.attach_online_order(online_order)

    # The sale must match what the customer paid
    if not online_order.has_correct_total():
        await save_failure(context, order=order, failure=OrderFailure.WRONG_TOTAL)
        return

    # No partial sale: every product must be known
    lines = []
    unknown_products = []
    for order_line in online_order.lines:
        product = await context.product_repository.get_by_online_id(
            order_line.online_product_id
        )
        if not product:
            unknown_products.append(order_line.online_product_id)
            continue

        line = SaleLine(
            pos_product_id=product.pos_id,
            quantity=order_line.quantity,
            price=order_line.price,
        )
        lines.append(line)

    if unknown_products:
        await save_failure(
            context,
            order=order,
            failure=OrderFailure.UNKNOWN_PRODUCTS,
            unknown_products=unknown_products,
        )
        return

    sale = Sale(
        lines=lines,
        shipping_amount=online_order.shipping_amount,
        discount_amount=online_order.discount_amount,
    )

    try:
        pos_manager = await context.get_pos_manager()
        await pos_manager.create_sale(sale)
    except POSError:
        await save_failure(context, order=order, failure=OrderFailure.POS_UNAVAILABLE)
    else:
        order.mark_as_sold()
        await context.order_repository.update(order)


async def save_failure(
    context: ContextProtocol,
    /,
    order: Order,
    failure: OrderFailure,
    unknown_products: Sequence[str] = (),
) -> None:
    logger.error(f"Order {order.order_number} still to sell: {failure}")
    order.mark_as_failed(failure=failure, unknown_products=unknown_products)
    await context.order_repository.update(order)
