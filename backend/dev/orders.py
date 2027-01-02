import asyncio
import logging
import uuid
from decimal import Decimal

from app.core.settings import Settings
from app.domain.orders.entities import (
    OnlineOrder,
    OnlineOrderLine,
    Order,
    OrderFailure,
)
from app.infrastructure.mongo.repositories.orders import OrderRepository
from app.infrastructure.mongo.resource import MongoResource

logger = logging.getLogger("dev.orders")

# Far from the ids of the real orders
FIRST_EXTERNAL_ID = 900_000_001
SHIPPING_AMOUNT = Decimal("5.00")


def create_line(name: str, quantity: int, price: str) -> OnlineOrderLine:
    return OnlineOrderLine(
        online_product_id=uuid.uuid7().hex,
        name=name,
        quantity=quantity,
        price=Decimal(price),
    )


def create_order(
    external_id: int,
    failure: OrderFailure,
    lines: list[OnlineOrderLine],
) -> Order:
    order = Order.create(external_id=external_id, order_number=str(external_id))

    total_amount = SHIPPING_AMOUNT
    for line in lines:
        total_amount += line.quantity * line.price
    if failure == OrderFailure.WRONG_TOTAL:
        total_amount -= Decimal("5.00")

    # Without lines: the online shop could not give the order
    if lines:
        online_order = OnlineOrder(
            external_id=external_id,
            order_number=order.order_number,
            lines=lines,
            shipping_amount=SHIPPING_AMOUNT,
            total_amount=total_amount,
        )
        order.attach_online_order(online_order)

    unknown_products = []
    if failure == OrderFailure.UNKNOWN_PRODUCTS:
        unknown_products.append(lines[0].online_product_id)
    order.mark_as_failed(failure=failure, unknown_products=unknown_products)

    return order


CASES: dict[OrderFailure, list[OnlineOrderLine]] = {
    OrderFailure.UNKNOWN_PRODUCTS: [
        create_line(name="La Trappe Oak Aged 37.5cL", quantity=2, price="12.45"),
        create_line(name="Orval 33cL", quantity=6, price="3.24"),
    ],
    OrderFailure.POS_UNAVAILABLE: [
        create_line(name="Chimay Bleue 33cL", quantity=12, price="2.35"),
        create_line(name="Cantillon Gueuze 37.5cL", quantity=1, price="9.05"),
    ],
    OrderFailure.WRONG_TOTAL: [
        create_line(name="Westmalle Triple 33cL", quantity=12, price="3.40"),
        create_line(name="Rochefort 8 33cL", quantity=6, price="3.50"),
    ],
    OrderFailure.ONLINE_SHOP_UNAVAILABLE: [],
    OrderFailure.ORDER_NOT_FOUND: [],
}


async def main() -> None:
    """Create one order to sell for each failure, in the local database.

    Run it again to start over: only the orders it created are replaced.
    Usage: just orders
    """
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    # Always the local MongoDB, whatever the value of MONGO_LOCAL
    settings = Settings(mongo_local=True)
    resource = await MongoResource.from_settings(settings)
    repository = OrderRepository(database=resource.database)

    for external_id, (failure, lines) in enumerate(
        CASES.items(), start=FIRST_EXTERNAL_ID
    ):
        existing_order = await repository.get_by_external_id(external_id)
        if existing_order:
            await repository.remove(existing_order)

        order = create_order(external_id=external_id, failure=failure, lines=lines)
        await repository.save(order)
        logger.info(f"Order {order.order_number}: {failure}")

    await resource.release()


if __name__ == "__main__":
    asyncio.run(main())
