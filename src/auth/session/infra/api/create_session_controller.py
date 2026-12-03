from src.auth.session.application.session_creator import SessionCreator
from src.shared.domain.exceptions.domain_error import InvalidCredentials
from src.shared.infra.api.error_response import ErrorResponse, UnauthorizedError
from src.shared.infra.api.success_response import OkResponse, SuccessResponse


class CreateSessionController:
    def __init__(self, use_case: SessionCreator) -> None:
        self._creator = use_case

    async def create(self, identification: str, password: str) -> SuccessResponse | ErrorResponse:
        try:
            result = await self._creator.execute(identification=identification, password=password)
        except InvalidCredentials as error:
            return UnauthorizedError(error=error.to_primitives())
        return OkResponse(data=result)
