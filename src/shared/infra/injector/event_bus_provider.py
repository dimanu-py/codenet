from dishka import Provider, Scope, collect, provide
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.domain.event_bus.domain_event_subscriber import DomainEventSubscriber
from src.shared.domain.event_bus.event_bus import EventBus
from src.shared.infra.event_bus.postgres_event_bus import PostgresEventBus
from src.shared.infra.injector.provider_registry import dependency_provider


@dependency_provider
class EventBusProvider(Provider):
    scope = Scope.REQUEST

    subscribers = collect(DomainEventSubscriber)

    @provide
    def event_bus(self, session: AsyncSession, subscribers: list[DomainEventSubscriber]) -> EventBus:
        return PostgresEventBus(session=session, subscribers=subscribers)
