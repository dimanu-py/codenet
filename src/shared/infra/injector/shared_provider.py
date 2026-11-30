from dishka import Provider, Scope, provide

from src.shared.delivery.settings import Settings
from src.shared.domain.clock import Clock
from src.shared.domain.uuid_generator import UuidGenerator
from src.shared.infra.datetime_clock import DatetimeClock
from src.shared.infra.injector.provider_registry import dependency_provider
from src.shared.infra.native_uuid_generator import NativeUuidGenerator


@dependency_provider
class SharedProvider(Provider):
    scope = Scope.APP

    @provide
    def settings(self) -> Settings:
        return Settings()  # type: ignore[call-arg]

    @provide
    def datetime_clock(self) -> Clock:
        return DatetimeClock()

    @provide
    def uuid_generator(self) -> UuidGenerator:
        return NativeUuidGenerator()
