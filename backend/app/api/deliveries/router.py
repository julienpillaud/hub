from fastapi import APIRouter, UploadFile, status

from app.api.dependencies.app import CommandDomain
from app.domain.deliveries.entities import Delivery
from app.domain.deliveries.use_cases import create_delivery

router = APIRouter(prefix="/deliveries", tags=["Deliveries"])


@router.post("", status_code=status.HTTP_201_CREATED, summary="Create a delivery")
async def create_delivery_endpoint(
    domain: CommandDomain,
    file: UploadFile,
) -> Delivery:
    return await domain.run(create_delivery, document=file.file)
