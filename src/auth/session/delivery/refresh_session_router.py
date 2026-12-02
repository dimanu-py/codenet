from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.auth.session.infra.api.refresh_session_controller import RefreshSessionController
from src.shared.delivery.fastapi_response import FastAPIResponse
from src.shared.infra.api.error_response import UnauthorizedError, UnprocessableEntityError
from src.shared.infra.api.success_response import OkResponse

refresh_session_router = APIRouter(route_class=DishkaRoute)


class RefreshSessionRequest(BaseModel):
    refresh_token: str = Field(..., description="Previous session refresh token")


@refresh_session_router.post(
    "/refresh",
    responses={
        status.HTTP_200_OK: {"model": OkResponse},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": UnprocessableEntityError},
        status.HTTP_401_UNAUTHORIZED: {"model": UnauthorizedError},
    },
)
async def refresh_session(
    request: RefreshSessionRequest, controller: FromDishka[RefreshSessionController]
) -> JSONResponse:
    result = await controller.refresh(refresh_token=request.refresh_token)
    return FastAPIResponse.as_json(result)
