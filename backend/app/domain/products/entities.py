from typing import Annotated

from cleanstack import BaseEntity
from pydantic import BaseModel, Field, JsonValue, PositiveInt

from app.domain.entities import DateTime, DecimalType


class Product(BaseEntity):
    pos_id: str
    online_id: str | None
    purchase_price: Annotated[DecimalType, Field(gt=0, decimal_places=4)]
    fields: dict[str, JsonValue] = Field(default_factory=dict)
    created_at: DateTime
    updated_at: DateTime


class StockEntry(BaseModel):
    pos_product_id: str
    quantity: PositiveInt
