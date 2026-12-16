import logging

from fastapi import FastAPI

from {package}.core.settings import get_settings

logger = logging.getLogger(__name__)
SHORTCUTS_ON = "Development shortcuts are on. The checks of production are skipped."


def create_app() -> FastAPI:
    settings = get_settings()
    if settings.shortcuts:
        logger.warning(SHORTCUTS_ON)
    return FastAPI()


app = create_app()
