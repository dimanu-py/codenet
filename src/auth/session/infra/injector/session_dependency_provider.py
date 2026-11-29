from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.account.domain.account_repository import AccountRepository
from src.auth.session.application.session_authenticator import SessionAuthenticator
from src.auth.session.application.session_refresher import SessionRefresher
from src.auth.session.application.session_revoker import SessionRevoker
from src.auth.session.domain.access_token_issuer import AccessTokenIssuer
from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.auth.session.domain.session_repository import SessionRepository
from src.auth.session.domain.token_verifier import TokenVerifier
from src.auth.session.infra.api.authenticate_session_controller import AuthenticateSessionController
from src.auth.session.infra.api.refresh_session_controller import RefreshSessionController
from src.auth.session.infra.api.revoke_session_controller import RevokeSessionController
from src.auth.session.infra.hmac_refresh_token_issuer import HmacRefreshTokenIssuer
from src.auth.session.infra.jwt_access_token_issuer import JwtAccessTokenIssuer
from src.auth.session.infra.jwt_token_verifier import JwtTokenVerifier
from src.auth.session.infra.persistence.postgres_session_repository import PostgresSessionRepository
from src.auth.shared.infra.argon_password_manager import ArgonPasswordManager
from src.shared.delivery.settings import Settings
from src.shared.infra.datetime_clock import DatetimeClock
from src.shared.infra.injector.provider_registry import dependency_provider
from src.shared.infra.native_uuid_generator import NativeUuidGenerator


@dependency_provider
class SessionDependencyProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def refresh_token_issuer(self, settings: Settings) -> RefreshTokenIssuer:
        return HmacRefreshTokenIssuer(settings=settings.refresh_token)

    @provide
    def access_token_issuer(self, settings: Settings) -> AccessTokenIssuer:
        return JwtAccessTokenIssuer(settings=settings.jwt)

    @provide
    def token_verifier(self, settings: Settings) -> TokenVerifier:
        return JwtTokenVerifier(settings=settings.jwt)

    @provide
    def session_repository(self, session: AsyncSession) -> SessionRepository:
        return PostgresSessionRepository(session=session)

    @provide
    def authenticate_session_controller(
        self,
        account_repository: AccountRepository,
        access_token_issuer: AccessTokenIssuer,
        refresh_token_issuer: RefreshTokenIssuer,
        session_repository: SessionRepository,
    ) -> AuthenticateSessionController:
        return AuthenticateSessionController(
            use_case=SessionAuthenticator(
                password_verifier=ArgonPasswordManager(),
                access_token_issuer=access_token_issuer,
                account_repository=account_repository,
                refresh_token_issuer=refresh_token_issuer,
                session_repository=session_repository,
                clock=DatetimeClock(),
                id_generator=NativeUuidGenerator(),
            ),
        )

    @provide
    def refresh_session_controller(
        self,
        session_repository: SessionRepository,
        refresh_token_issuer: RefreshTokenIssuer,
        access_token_issuer: AccessTokenIssuer,
    ) -> RefreshSessionController:
        return RefreshSessionController(
            use_case=SessionRefresher(
                session_repository=session_repository,
                clock=DatetimeClock(),
                id_generator=NativeUuidGenerator(),
                refresh_token_issuer=refresh_token_issuer,
                access_token_issuer=access_token_issuer,
            ),
        )

    @provide
    def revoke_session_controller(
        self, session_repository: SessionRepository, refresh_token_issuer: RefreshTokenIssuer
    ) -> RevokeSessionController:
        return RevokeSessionController(
            use_case=SessionRevoker(
                repository=session_repository, refresh_token_issuer=refresh_token_issuer, clock=DatetimeClock()
            ),
        )
