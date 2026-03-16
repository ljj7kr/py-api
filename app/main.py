from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from time import perf_counter
from typing import Any, cast

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exception_handler import (
    app_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.core.exceptions import AppException
from app.core.logging import get_logger, setup_logging
from app.db.session import ping_database

setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    if settings.check_database_on_startup:
        ping_database()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        docs_url=settings.docs_url,
        redoc_url=settings.redoc_url,
        servers=[server.model_dump(exclude_none=True) for server in settings.openapi_servers],
        lifespan=lifespan,
    )

    app.add_exception_handler(AppException, cast(Any, app_exception_handler))
    app.add_exception_handler(RequestValidationError, cast(Any, validation_exception_handler))
    app.add_exception_handler(Exception, cast(Any, unhandled_exception_handler))

    @app.middleware("http")
    async def log_http_request(request: Request, call_next) -> Response:
        started_at = perf_counter()
        response = await call_next(request)
        elapsed_seconds = perf_counter() - started_at
        duration = format_duration(elapsed_seconds)
        client_ip = get_client_ip(request)
        logger.info(
            "rcv ip=%s method=%s path=%s status=%s duration=%s",
            client_ip,
            request.method,
            request.url.path,
            response.status_code,
            duration,
        )
        return response

    @app.get("/", summary="Root")
    def root() -> dict[str, str]:
        return {
            "name": settings.app_name,
            "environment": settings.environment,
            "version": settings.app_version,
        }

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()


def format_duration(elapsed_seconds: float) -> str:
    elapsed_microseconds = elapsed_seconds * 1_000_000
    if elapsed_microseconds >= 1000:
        elapsed_milliseconds = elapsed_microseconds / 1000
        return f"{elapsed_milliseconds:.0f}ms"
    return f"{elapsed_microseconds:.0f}us"


def get_client_ip(request: Request) -> str:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",", maxsplit=1)[0].strip()
    if request.client is not None:
        return request.client.host
    return "-"
