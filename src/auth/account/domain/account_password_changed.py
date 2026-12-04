from src.shared.domain.event_bus.domain_event import DomainEvent, DomainEventAttributes


class AccountPasswordChangedAttributes(DomainEventAttributes):
    account_id: str


class AccountPasswordChanged(DomainEvent):
    name = "codenet.v1.account.password_changed"
    attributes: AccountPasswordChangedAttributes
