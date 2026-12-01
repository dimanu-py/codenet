from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ValidationError

from src.auth.session.domain.token_verifier import TokenVerifier
from src.shared.domain.exceptions.domain_error import AuthenticationError


class JwtClaims(BaseModel):
    sub: str
    iat: int
    exp: int

    @property
    def account_id(self) -> str:
        return self.sub


def resolve_account_id(verifier: TokenVerifier, token: HTTPAuthorizationCredentials | None) -> str:
    if token is None:
        raise TokenNotProvided()
    raw_claims = verifier.verify(token.credentials)
    try:
        claims = JwtClaims.model_validate(raw_claims)
        return claims.account_id
    except ValidationError as error:
        raise InvalidClaimShape() from error


@inject
async def current_account_id(
    verifier: FromDishka[TokenVerifier],
    token: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
) -> str:
    return resolve_account_id(verifier=verifier, token=token)


class TokenNotProvided(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(message="Access token haven't been specified")


class InvalidClaimShape(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(message="Decoded claims have missing fields")
