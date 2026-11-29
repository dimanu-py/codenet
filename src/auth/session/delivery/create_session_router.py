from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm

from src.auth.session.infra.api.create_session_controller import CreateSessionController
from src.shared.delivery.fastapi_response import FastAPIResponse
from src.shared.infra.api.error_response import UnauthorizedError, UnprocessableEntityError
from src.shared.infra.api.success_response import OkResponse

create_session_router = APIRouter(route_class=DishkaRoute)


@create_session_router.post(
    "/login",
    responses={
        status.HTTP_200_OK: {"model": OkResponse},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"model": UnprocessableEntityError},
        status.HTTP_401_UNAUTHORIZED: {"model": UnauthorizedError},
    },
)
async def create_session(
    login_form: Annotated[OAuth2PasswordRequestForm, Depends()],
    controller: FromDishka[CreateSessionController],
) -> JSONResponse:
    result = await controller.create(
        identification=login_form.username,
        password=login_form.password,
    )
    return FastAPIResponse.as_json(result)
