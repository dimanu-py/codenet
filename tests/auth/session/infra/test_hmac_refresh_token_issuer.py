import pytest
from expects import be_empty, expect

from src.auth.session.infra.hmac_refresh_token_issuer import HmacRefreshTokenIssuer


@pytest.mark.integration
class TestHmacRefreshTokenIssuer:
    def test_should_generate_plain_refresh_token(self) -> None:
        issuer = HmacRefreshTokenIssuer()

        refresh_token = issuer.generate()

        expect(refresh_token).not_to(be_empty)
