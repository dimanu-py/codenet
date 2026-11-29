from fastapi import Request
from fastapi.responses import JSONResponse

from src.shared.delivery.fastapi_response import FastAPIResponse
from src.shared.infra.api.error_response import (
    InternalServerError,
    UnauthorizedError,
    UnprocessableEntityError,
)


async def unexpected_exception_handler(
    _: Request,
    __: Exception,
) -> JSONResponse:
    return FastAPIResponse.as_json(InternalServerError())


async def invalid_access_token_handler(_: Request, __: Exception) -> JSONResponse:
    return FastAPIResponse.as_json(UnauthorizedError(error={"type": "authentication_error", "message": "Unauthorized"}))


async def sindri_validation_error_handler(
    _: Request,
    error: Exception,
) -> JSONResponse:
    return FastAPIResponse.as_json(
        UnprocessableEntityError(error={"type": "validation_error", "message": error.message})
    )
