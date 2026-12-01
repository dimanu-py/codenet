from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.auth.session.infra.api.revoke_session_controller import RevokeSessionController
from src.shared.delivery.fastapi_response import FastAPIResponse
from src.shared.infra.api.success_response import AcceptedResponse

revoke_session_router = APIRouter(route_class=DishkaRoute)


class RevokeSessionRequest(BaseModel):
    refresh_token: str = Field(..., min_length=1, description="Session refresh token to revoke")


@revoke_session_router.put(
    "/revoke",
    responses={
        status.HTTP_202_ACCEPTED: {"model": AcceptedResponse},
    },
)
async def revoke_session(
    request: RevokeSessionRequest, controller: FromDishka[RevokeSessionController]
) -> JSONResponse:
    result = await controller.revoke(refresh_token=request.refresh_token)
    return FastAPIResponse.as_json(result)
