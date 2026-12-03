from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.auth.account.infra.api.change_account_password_controller import ChangeAccountPasswordController
from src.auth.session.delivery.current_account_id import current_account_id
from src.shared.delivery.fastapi_response import FastAPIResponse
from src.shared.infra.api.error_response import ResourceNotFoundError, UnauthorizedError, UnprocessableEntityError
from src.shared.infra.api.success_response import AcceptedResponse

change_account_password_router = APIRouter(route_class=DishkaRoute)


class ChangeAccountPasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, description="The current password")
    new_password: str = Field(..., min_length=1, description="New password to change")


@change_account_password_router.patch(
    "/password",
    responses={
        status.HTTP_202_ACCEPTED: {"model": AcceptedResponse},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": UnprocessableEntityError},
        status.HTTP_401_UNAUTHORIZED: {"model": UnauthorizedError},
        status.HTTP_404_NOT_FOUND: {"model": ResourceNotFoundError},
    },
)
async def change_password(
    request: ChangeAccountPasswordRequest,
    controller: FromDishka[ChangeAccountPasswordController],
    account_id: str = Depends(current_account_id),
) -> JSONResponse:
    result = await controller.change_password(
        account_id=account_id, current_password=request.current_password, new_password=request.new_password
    )
    return FastAPIResponse.as_json(result)
