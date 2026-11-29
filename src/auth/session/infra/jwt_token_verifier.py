import jwt

from src.auth.session.domain.token_verifier import TokenVerifier
from src.shared.delivery.settings import JwtSettings
from src.shared.domain.exceptions.domain_error import AuthenticationError


class JwtTokenVerifier(TokenVerifier):
    def __init__(self, settings: JwtSettings) -> None:
        self._secret_key = settings.secret_key
        self._algorithm = settings.algorithm

    def verify(self, token: str) -> dict:
        try:
            return jwt.decode(
                token,
                self._secret_key,
                algorithms=[self._algorithm],
                options={"require": ["exp", "sub"]},
            )
        except jwt.ExpiredSignatureError as error:
            raise ExpiredAccessToken() from error
        except (jwt.DecodeError, jwt.InvalidSignatureError, jwt.MissingRequiredClaimError) as error:
            raise InvalidTokenSignature() from error


class ExpiredAccessToken(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(message="Access token is expired")


class InvalidTokenSignature(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(message="Access token has invalid signature")
