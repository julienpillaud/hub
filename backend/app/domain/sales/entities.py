from pydantic import BaseModel, PositiveInt

from app.domain.entities import DecimalType


class SaleLine(BaseModel):
    pos_id: str
    quantity: PositiveInt
    unit_price: DecimalType


class Sale(BaseModel):
    reference: str
    lines: list[SaleLine]
