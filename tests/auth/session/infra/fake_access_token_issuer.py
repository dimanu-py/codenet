from typing import override

from src.auth.session.domain.access_token_issuer import AccessTokenIssuer


class FakeAccessTokenIssuer(AccessTokenIssuer):
    def __init__(self, token: dict) -> None:
        self._token = token
        self.received_account_id: str | None = None

    @override
    async def generate_token(self, account_id: str) -> dict:
        self.received_account_id = account_id
        return self._token
