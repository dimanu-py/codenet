import pytest
from expects import be_empty, expect

from src.auth.session.infra.hmac_refresh_token_issuer import HmacRefreshTokenIssuer
from src.shared.delivery.settings import Settings


@pytest.mark.integration
class TestHmacRefreshTokenIssuer:
    def setup_method(self) -> None:
        self._settings = Settings(
            HMAC_REFRESH_TOKEN_KEY="a785aa952dba5662867b8a2f907d3361ac8a4fd0c97708df0bfcd2066424f105"
        )
        self._issuer = HmacRefreshTokenIssuer(settings=self._settings)

    def test_should_generate_plain_refresh_token(self) -> None:
        refresh_token = self._issuer.generate()

        expect(refresh_token).not_to(be_empty)

    def test_should_hash_an_existing_plain_refresh_token(self) -> None:
        refresh_token = self._issuer.generate()

        hashed_refresh_token = self._issuer.hash(refresh_token)

        expect(hashed_refresh_token).not_to(be_empty)
