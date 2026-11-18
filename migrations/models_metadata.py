"""
This  module is needed for alembic to detect correctly all models of the project.

When we import Base.metadata in the env.py file it will include all the models that inherit from it only if these models
have already been imported. To keep the env.py file clean, we import the Base.metadata in this file and then import all the
needed models.
"""
from src.auth.account.infra.persistence.account_model import AccountModel
from src.auth.session.infra.persistence.session_model import SessionModel
from src.backoffice.user.infra.persistence.user_model import UserModel
from src.shared.infra.event_bus.domain_event_dead_letter_model import DomainEventDeadLetterModel
from src.shared.infra.event_bus.domain_event_to_consume_model import DomainEventToConsumeModel
from src.shared.infra.persistence.sqlalchemy.base import Base

base = Base

_ = UserModel
_ = AccountModel
_ = SessionModel
_ = DomainEventToConsumeModel
_ = DomainEventDeadLetterModel