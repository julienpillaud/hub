import asyncio
import datetime
import logging
import uuid
from decimal import Decimal
from typing import NamedTuple

from app.core.settings import Settings
from app.domain.orders.entities import (
    OnlineOrder,
    OnlineOrderLine,
    Order,
    OrderFailure,
)
from app.domain.products.entities import Product
from app.infrastructure.mongo.repositories.orders import OrderRepository
from app.infrastructure.mongo.repositories.products import ProductRepository
from app.infrastructure.mongo.resource import MongoResource

logger = logging.getLogger("dev.orders")

# Far from the ids of the real orders
FIRST_EXTERNAL_ID = 900_000_001
POS_ID_PREFIX = "dev-"
SHIPPING_AMOUNT = Decimal("5.00")
# The only product missing in the hub
UNKNOWN_PRODUCT = "La Trappe Oak Aged 37.5cL"


def create_line(name: str, quantity: int, price: str) -> OnlineOrderLine:
    return OnlineOrderLine(
        online_product_id=uuid.uuid7().hex,
        name=name,
        quantity=quantity,
        price=Decimal(price),
    )


class Case(NamedTuple):
    failure: OrderFailure
    lines: list[OnlineOrderLine]
    discount_amount: Decimal = Decimal(0)
    handled: bool = False


# What the online shop contains, and the result of "Envoyer en caisse" with the fakes
CASES = [
    # Same problem
    Case(
        failure=OrderFailure.UNKNOWN_PRODUCTS,
        lines=[
            create_line(name=UNKNOWN_PRODUCT, quantity=2, price="12.45"),
            create_line(name="Orval 33cL", quantity=6, price="3.24"),
        ],
    ),
    # Sold, with its discount
    Case(
        failure=OrderFailure.POS_UNAVAILABLE,
        lines=[
            create_line(name="Chimay Bleue 33cL", quantity=12, price="2.35"),
            create_line(name="Cantillon Gueuze 37.5cL", quantity=1, price="9.05"),
        ],
        discount_amount=Decimal("5.00"),
    ),
    # Same problem
    Case(
        failure=OrderFailure.WRONG_TOTAL,
        lines=[
            create_line(name="Westmalle Triple 33cL", quantity=12, price="3.40"),
            create_line(name="Rochefort 8 33cL", quantity=6, price="3.50"),
        ],
    ),
    # New problem: unknown products
    Case(
        failure=OrderFailure.ONLINE_SHOP_UNAVAILABLE,
        lines=[create_line(name=UNKNOWN_PRODUCT, quantity=3, price="12.45")],
    ),
    # Same problem
    Case(failure=OrderFailure.ORDER_NOT_FOUND, lines=[]),
    # Sold
    Case(
        failure=OrderFailure.UNEXPECTED_ERROR,
        lines=[create_line(name="Saison Dupont 33cL", quantity=6, price="2.60")],
    ),
    # Not in the orders to send
    Case(
        failure=OrderFailure.UNKNOWN_PRODUCTS,
        lines=[create_line(name=UNKNOWN_PRODUCT, quantity=1, price="12.45")],
        handled=True,
    ),
]


def create_online_order(external_id: int, case: Case) -> OnlineOrder:
    total_amount = SHIPPING_AMOUNT - case.discount_amount
    for line in case.lines:
        total_amount += line.quantity * line.price
    if case.failure == OrderFailure.WRONG_TOTAL:
        total_amount -= Decimal("2.00")

    return OnlineOrder(
        external_id=external_id,
        order_number=str(external_id),
        lines=case.lines,
        shipping_amount=SHIPPING_AMOUNT,
        discount_amount=case.discount_amount,
        total_amount=total_amount,
    )


def create_order(online_order: OnlineOrder, case: Case) -> Order:
    order = Order.create(
        external_id=online_order.external_id,
        order_number=online_order.order_number,
    )
    order.set_handled(case.handled)

    # The online shop could not give the order
    if case.failure in {
        OrderFailure.ONLINE_SHOP_UNAVAILABLE,
        OrderFailure.ORDER_NOT_FOUND,
    }:
        order.mark_as_failed(failure=case.failure)
        return order

    order.attach_online_order(online_order)
    unknown_products = []
    for line in online_order.lines:
        if line.name == UNKNOWN_PRODUCT:
            unknown_products.append(line.online_product_id)
    order.mark_as_failed(failure=case.failure, unknown_products=unknown_products)
    return order


def create_product(line: OnlineOrderLine) -> Product:
    now = datetime.datetime.now(datetime.UTC)
    return Product(
        id=uuid.uuid7(),
        pos_id=f"{POS_ID_PREFIX}{line.online_product_id}",
        online_id=line.online_product_id,
        purchase_price=Decimal("1.00"),
        created_at=now,
        updated_at=now,
    )


async def main() -> None:
    """Create one order for each failure and a handled one, in the local database.

    The orders are also in the fake online shop, and their products in the hub: with
    POS_MODE=fake and ONLINE_SHOP_MODE=fake, "Envoyer en caisse" gives a different
    result for each one (see CASES).
    Run it again to start over: only what it created is replaced.
    Usage: just orders
    """
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    # Always the local MongoDB, whatever the value of MONGO_LOCAL
    settings = Settings(mongo_local=True)
    resource = await MongoResource.from_settings(settings)
    database = resource.database
    order_repository = OrderRepository(database=database)
    product_repository = ProductRepository(database=database)

    # Remove what was created the last time
    created_orders = {"external_id": {"$gte": FIRST_EXTERNAL_ID}}
    await database["orders"].delete_many(created_orders)
    await database["online_orders"].delete_many(created_orders)
    created_products = {"pos_id": {"$regex": f"^{POS_ID_PREFIX}"}}
    await database["products"].delete_many(created_products)

    for external_id, case in enumerate(CASES, start=FIRST_EXTERNAL_ID):
        online_order = create_online_order(external_id=external_id, case=case)
        if case.failure != OrderFailure.ORDER_NOT_FOUND:
            await database["online_orders"].insert_one(online_order.model_dump())

        for line in case.lines:
            if line.name != UNKNOWN_PRODUCT:
                product = create_product(line)
                await product_repository.repository.save(product)

        order = create_order(online_order=online_order, case=case)
        await order_repository.save(order)
        logger.info(f"Order {order.order_number}: {case.failure} ({order.status})")

    await resource.release()


if __name__ == "__main__":
    asyncio.run(main())
