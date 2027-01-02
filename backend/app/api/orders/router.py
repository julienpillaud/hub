from fastapi import APIRouter, Depends, status

from app.api.dependencies.app import CommandDomain
from app.api.dependencies.wizishop import check_wizishop_secret
from app.domain.orders.use_cases import create_order
from app.infrastructure.wizishop.webhook import WizishopWebhook

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post(
    "",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Create an order",
    dependencies=[Depends(check_wizishop_secret)],
)
async def create_order_endpoint(
    domain: CommandDomain,
    webhook: WizishopWebhook,
) -> None:
    await domain.run(
        create_order,
        external_id=webhook.external_id,
        order_number=webhook.order_number,
        paid=webhook.paid,
    )
