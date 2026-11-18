import hashlib
import hmac
import secrets
from typing import override

from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.shared.delivery.settings import RefreshTokenSettings


class HmacRefreshTokenIssuer(RefreshTokenIssuer):
    _ENTROPY_BYTES = 64

    def __init__(self, settings: RefreshTokenSettings) -> None:
        self._server_key = bytes.fromhex(settings.server_key)

    @override
    def generate(self) -> str:
        return secrets.token_urlsafe(self._ENTROPY_BYTES)

    @override
    def hash(self, plain_token: str) -> str:
        return hmac.new(self._server_key, plain_token.encode(), hashlib.sha256).hexdigest()
