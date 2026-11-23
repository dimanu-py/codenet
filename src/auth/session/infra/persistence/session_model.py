from datetime import datetime
from typing import Self

from sqlalchemy import UUID, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from src.auth.session.domain.session import Session
from src.shared.infra.persistence.sqlalchemy.base import Base


class SessionModel(Base):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True)
    account_id: Mapped[str] = mapped_column(UUID(as_uuid=False))
    refresh_token: Mapped[str] = mapped_column(String, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    previous_session_id: Mapped[str] = mapped_column(UUID(as_uuid=False), nullable=True)

    @classmethod
    def from_domain(cls, session: Session) -> Self:
        return cls(**session.to_primitives())

    def update_from_domain(self, session: Session) -> None:
        primitives = session.to_primitives()
        self.account_id = primitives["account_id"]
        self.refresh_token = primitives["refresh_token"]
        self.created_at = primitives["created_at"]
        self.expires_at = primitives["expires_at"]
        self.revoked_at = primitives["revoked_at"]
        self.previous_session_id = primitives["previous_session_id"]

    def to_domain(self) -> Session:
        return Session(
            id=self.id,
            account_id=self.account_id,
            refresh_token=self.refresh_token,
            created_at=self.created_at,
            expires_at=self.expires_at,
            revoked_at=self.revoked_at,
            previous_session_id=self.previous_session_id,
        )
