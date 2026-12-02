from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from src.auth.session.delivery.current_account_id import current_account_id
from src.auth.session.infra.api.revoke_all_sessions_controller import RevokeAllSessionsController
from src.shared.delivery.fastapi_response import FastAPIResponse
from src.shared.infra.api.error_response import UnauthorizedError, UnprocessableEntityError
from src.shared.infra.api.success_response import AcceptedResponse

revoke_all_sessions_router = APIRouter(route_class=DishkaRoute)


@revoke_all_sessions_router.post(
    "/revoke-all",
    responses={
        status.HTTP_202_ACCEPTED: {"model": AcceptedResponse},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": UnprocessableEntityError},
        status.HTTP_401_UNAUTHORIZED: {"model": UnauthorizedError},
    },
)
async def revoke_all_sessions(
    controller: FromDishka[RevokeAllSessionsController], account_id: str = Depends(current_account_id)
) -> JSONResponse:
    result = await controller.revoke_all(account_id=account_id)
    return FastAPIResponse.as_json(result)
