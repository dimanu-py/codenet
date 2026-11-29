import time

import jwt
import pytest
from expects import equal, expect

from src.auth.session.infra.jwt_token_verifier import ExpiredAccessToken, InvalidTokenSignature, JwtTokenVerifier
from src.shared.delivery.settings import JwtSettings


@pytest.mark.unit
class TestJwtTokenVerifier:
    _SECRET_KEY = "test-secret-key-that-is-long-enough-for-hs256"
    _ALGORITHM = "HS256"
    _AN_ACCOUNT_ID = "account-1"

    def setup_method(self) -> None:
        self._verifier = JwtTokenVerifier(
            settings=JwtSettings(secret_key=self._SECRET_KEY, algorithm=self._ALGORITHM, expires_in=3600)
        )

    def test_should_return_claims_for_valid_token(self) -> None:
        now = int(time.time())
        token = jwt.encode(
            {"sub": self._AN_ACCOUNT_ID, "iat": now, "exp": now + 3600},
            self._SECRET_KEY,
            algorithm=self._ALGORITHM,
        )

        claims = self._verifier.verify(token)

        expect(claims["sub"]).to(equal(self._AN_ACCOUNT_ID))

    def test_should_reject_expired_token(self) -> None:
        now = int(time.time())
        token = jwt.encode(
            {"sub": self._AN_ACCOUNT_ID, "iat": now - 7200, "exp": now - 3600},
            self._SECRET_KEY,
            algorithm=self._ALGORITHM,
        )

        with pytest.raises(ExpiredAccessToken):
            self._verifier.verify(token)

    def test_should_reject_token_with_invalid_signature(self) -> None:
        token = jwt.encode(
            {"sub": "account-1", "exp": int(time.time()) + 3600},
            "a-completely-different-secret-key",
            algorithm=self._ALGORITHM,
        )

        with pytest.raises(InvalidTokenSignature):
            self._verifier.verify(token)

    def test_should_reject_token_without_subject_claim(self) -> None:
        token = jwt.encode(
            {"exp": int(time.time()) + 3600},
            self._SECRET_KEY,
            algorithm=self._ALGORITHM,
        )

        with pytest.raises(InvalidTokenSignature):
            self._verifier.verify(token)

    def test_should_reject_token_with_invalid_format(self) -> None:
        with pytest.raises(InvalidTokenSignature):
            self._verifier.verify("not-a-jwt")

    def test_should_reject_empty_token(self) -> None:
        with pytest.raises(InvalidTokenSignature):
            self._verifier.verify("")
