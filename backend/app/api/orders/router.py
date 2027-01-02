from cleanstack import EntityId
from fastapi import APIRouter, Depends, status

from app.api.dependencies.app import CommandDomain, QueryDomain
from app.api.dependencies.wizishop import check_wizishop_secret
from app.domain.orders.entities import Order, OrderStatus, OrderUpdate
from app.domain.orders.use_cases import (
    create_order,
    get_orders,
    sell_order,
    update_order,
)
from app.infrastructure.wizishop.webhook import WizishopWebhook

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("", summary="Get orders")
async def get_orders_endpoint(
    domain: QueryDomain,
    order_status: OrderStatus | None = None,
) -> list[Order]:
    return await domain.run(get_orders, status=order_status)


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


@router.post(
    "/{order_id}/sales",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Create the sale of an order",
)
async def sell_order_endpoint(
    domain: CommandDomain,
    order_id: EntityId,
) -> None:
    await domain.run(sell_order, order_id=order_id)


@router.patch(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Update an order",
)
async def update_order_endpoint(
    domain: CommandDomain,
    order_id: EntityId,
    data: OrderUpdate,
) -> None:
    await domain.run(update_order, order_id=order_id, data=data)
