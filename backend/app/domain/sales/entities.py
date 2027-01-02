from pydantic import BaseModel, PositiveInt

from app.domain.entities import DecimalType
from app.domain.orders.entities import OnlineOrderLine
from app.domain.products.entities import Product


class SaleLine(BaseModel):
    pos_product_id: str
    quantity: PositiveInt
    price: DecimalType


class Sale(BaseModel):
    lines: list[SaleLine]
    shipping_amount: DecimalType

    def add_line(self, product: Product, order_line: OnlineOrderLine) -> None:
        line = SaleLine(
            pos_product_id=product.pos_id,
            quantity=order_line.quantity,
            price=order_line.price,
        )
        self.lines.append(line)
