from typing import override

from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer


class FakeRefreshTokenIssuer(RefreshTokenIssuer):
    def __init__(self, raw_token: dict) -> None:
        self._raw_refresh_token = raw_token

    @override
    def generate(self) -> str:
        return self._raw_refresh_token["refresh_token"]

    @override
    def hash(self, plain_token: str) -> str:
        return self._raw_refresh_token["refresh_token"]
