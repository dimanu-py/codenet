import secrets
from typing import override

from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer


class HmacRefreshTokenIssuer(RefreshTokenIssuer):
    _ENTROPY_BYTES = 64

    def __init__(self) -> None: ...

    @override
    def generate(self) -> str:
        return secrets.token_urlsafe(self._ENTROPY_BYTES)
