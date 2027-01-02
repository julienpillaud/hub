from decimal import Decimal

from wizishop import AsyncWiziShopClient, OrderDetail
from wizishop.exceptions import WiziShopError

from app.domain.orders.entities import OnlineOrder, OnlineOrderLine
from app.domain.protocols import OnlineShopError, OnlineShopManagerProtocol


class WizishopManager(OnlineShopManagerProtocol):
    def __init__(self, client: AsyncWiziShopClient) -> None:
        self.client = client

    async def get_order(self, external_id: int) -> OnlineOrder | None:
        try:
            order = await self.client.orders.get(order_id=external_id)
        except WiziShopError as error:
            raise OnlineShopError(str(error)) from error

        return to_online_order(order) if order else None


def to_online_order(order: OrderDetail) -> OnlineOrder:
    lines = []
    for shipping in order.shippings:
        for sku in shipping.skus:
            line = OnlineOrderLine(
                online_product_id=sku.sku,
                name=sku.title,
                quantity=sku.quantity,
                price=Decimal(str(sku.price)),
            )
            lines.append(line)

    return OnlineOrder(
        external_id=order.id,
        order_number=order.public_id,
        lines=lines,
        shipping_amount=Decimal(str(order.total_shipping_amount)),
        discount_amount=Decimal(str(order.total_reduc_amount)),
        total_amount=Decimal(str(order.total_amount)),
    )
