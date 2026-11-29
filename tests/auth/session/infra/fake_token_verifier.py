from typing import override

from src.auth.session.domain.token_verifier import TokenVerifier


class FakeTokenVerifier(TokenVerifier):
    def __init__(self, claims: dict[str, str | int]) -> None:
        self._claims = claims

    @override
    def verify(self, token: str) -> dict:
        return self._claims
