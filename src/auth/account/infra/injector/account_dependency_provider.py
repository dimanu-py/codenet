from dishka import Provider, Scope, provide

from src.auth.account.application.account_signup import AccountSignup
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.account.infra.api.signup_account_controller import SignupAccountController
from src.auth.account.infra.persistence.postgres_account_repository import PostgresAccountRepository
from src.auth.shared.domain.password_manager import PasswordManager
from src.auth.shared.infra.argon_password_manager import ArgonPasswordManager
from src.shared.domain.clock import Clock
from src.shared.domain.event_bus.event_bus import EventBus
from src.shared.infra.injector.provider_registry import dependency_provider


@dependency_provider
class AccountDependencyProvider(Provider):
    scope = Scope.REQUEST

    account_repository = provide(PostgresAccountRepository, provides=AccountRepository, recursive=True)
    password_hasher = provide(ArgonPasswordManager, provides=PasswordManager)

    @provide
    def signup_controller(
        self,
        account_repository: AccountRepository,
        password_hasher: PasswordManager,
        event_bus: EventBus,
        datetime_clock: Clock,
    ) -> SignupAccountController:
        return SignupAccountController(
            use_case=AccountSignup(
                repository=account_repository,
                password_hasher=password_hasher,
                clock=datetime_clock,
                event_bus=event_bus,
            )
        )
