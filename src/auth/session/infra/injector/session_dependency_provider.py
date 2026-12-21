from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from auth.session.application.revoke_all_sessions_on_account_password_changed import (
    RevokeAllSessionsOnAccountPasswordChanged,
)
from shared.domain.event_bus.domain_event_subscriber import DomainEventSubscriber
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.session.application.all_sessions_revoker import AllSessionsRevoker
from src.auth.session.application.session_creator import SessionCreator
from src.auth.session.application.session_refresher import SessionRefresher
from src.auth.session.application.session_revoker import SessionRevoker
from src.auth.session.domain.access_token_issuer import AccessTokenIssuer
from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.auth.session.domain.session_repository import SessionRepository
from src.auth.session.domain.token_verifier import TokenVerifier
from src.auth.session.infra.api.create_session_controller import CreateSessionController
from src.auth.session.infra.api.refresh_session_controller import RefreshSessionController
from src.auth.session.infra.api.revoke_all_sessions_controller import RevokeAllSessionsController
from src.auth.session.infra.api.revoke_session_controller import RevokeSessionController
from src.auth.session.infra.hmac_refresh_token_issuer import HmacRefreshTokenIssuer
from src.auth.session.infra.jwt_access_token_issuer import JwtAccessTokenIssuer
from src.auth.session.infra.jwt_token_verifier import JwtTokenVerifier
from src.auth.session.infra.persistence.postgres_session_repository import PostgresSessionRepository
from src.auth.shared.infra.argon_password_manager import ArgonPasswordManager
from src.shared.delivery.settings import Settings
from src.shared.domain.clock import Clock
from src.shared.domain.uuid_generator import UuidGenerator
from src.shared.infra.injector.provider_registry import dependency_provider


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
    def create_session_controller(
        self,
        account_repository: AccountRepository,
        access_token_issuer: AccessTokenIssuer,
        refresh_token_issuer: RefreshTokenIssuer,
        session_repository: SessionRepository,
        datetime_clock: Clock,
        uuid_generator: UuidGenerator,
    ) -> CreateSessionController:
        return CreateSessionController(
            use_case=SessionCreator(
                password_verifier=ArgonPasswordManager(),
                access_token_issuer=access_token_issuer,
                account_repository=account_repository,
                refresh_token_issuer=refresh_token_issuer,
                session_repository=session_repository,
                clock=datetime_clock,
                id_generator=uuid_generator,
            ),
        )

    @provide
    def refresh_session_controller(
        self,
        session_repository: SessionRepository,
        refresh_token_issuer: RefreshTokenIssuer,
        access_token_issuer: AccessTokenIssuer,
        datetime_clock: Clock,
        uuid_generator: UuidGenerator,
    ) -> RefreshSessionController:
        return RefreshSessionController(
            use_case=SessionRefresher(
                session_repository=session_repository,
                clock=datetime_clock,
                id_generator=uuid_generator,
                refresh_token_issuer=refresh_token_issuer,
                access_token_issuer=access_token_issuer,
            ),
        )

    @provide
    def revoke_session_controller(
        self,
        session_repository: SessionRepository,
        refresh_token_issuer: RefreshTokenIssuer,
        datetime_clock: Clock,
    ) -> RevokeSessionController:
        return RevokeSessionController(
            use_case=SessionRevoker(
                repository=session_repository,
                refresh_token_issuer=refresh_token_issuer,
                clock=datetime_clock,
            ),
        )

    @provide
    def revoke_all_sessions_controller(self, all_sessions_revoker: AllSessionsRevoker) -> RevokeAllSessionsController:
        return RevokeAllSessionsController(use_case=all_sessions_revoker)

    @provide
    def revoke_all_sessions_on_account_password_changed(
        self, all_sessions_revoker: AllSessionsRevoker
    ) -> DomainEventSubscriber:
        return RevokeAllSessionsOnAccountPasswordChanged(use_case=all_sessions_revoker)

    @provide
    def all_sessions_revoker(self, session_repository: SessionRepository, datetime_clock: Clock) -> AllSessionsRevoker:
        return AllSessionsRevoker(
            repository=session_repository,
            clock=datetime_clock,
        )
