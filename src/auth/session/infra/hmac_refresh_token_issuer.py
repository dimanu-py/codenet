import secrets
from typing import override

from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.shared.delivery.settings import Settings


class HmacRefreshTokenIssuer(RefreshTokenIssuer):
    _ENTROPY_BYTES = 64

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @override
    def generate(self) -> str:
        return secrets.token_urlsafe(self._ENTROPY_BYTES)
