from enum import IntEnum

from pydantic import BaseModel


class PaidStatus(IntEnum):
    AWAITING_PREPARATION = 20
    PREPARING = 25
    PARTIALLY_SENT = 29
    SENT = 30
    DELIVERED = 35


class WebhookOrderContent(BaseModel):
    public_id: str


class WebhookOrder(BaseModel):
    id: int
    status_code: int
    content: WebhookOrderContent


class WebhookData(BaseModel):
    new: WebhookOrder


class WebhookEvent(BaseModel):
    data: WebhookData


class WizishopWebhook(BaseModel):
    event: WebhookEvent

    @property
    def external_id(self) -> int:
        return self.event.data.new.id

    @property
    def order_number(self) -> str:
        return self.event.data.new.content.public_id

    @property
    def paid(self) -> bool:
        return self.event.data.new.status_code in PaidStatus
