import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from app.api.dependencies.app import get_settings
from app.core.logger import logger
from app.core.settings import Settings


def check_wizishop_secret(
    settings: Annotated[Settings, Depends(get_settings)],
    wizishop_webhook_secret: Annotated[str, Header()] = "",
) -> None:
    if not secrets.compare_digest(
        settings.wizishop_webhook_secret.encode(),
        wizishop_webhook_secret.encode(),
    ):
        logger.warning("Wizishop webhook refused: invalid secret")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook secret",
        )
