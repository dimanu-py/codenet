from typing import override

from src.auth.session.domain.session import Session
from src.auth.session.domain.session_id import SessionId
from src.auth.session.domain.session_not_found import SessionNotFound
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.auth.session.domain.sessions import Sessions
from src.shared.domain.criteria.criteria import AndCriteria, Criteria, OrCriteria
from src.shared.domain.criteria.filter import Filter
from src.shared.domain.criteria.operator import Operator
from src.shared.domain.value_objects.optional import Optional


class InMemorySessionRepository(SessionRepository):
    def __init__(self) -> None:
        self._sessions_by_id: dict[SessionId, Session] = {}
        self._sessions_by_token: dict[SessionRefreshToken, Session] = {}

    @override
    async def save(self, session: Session) -> None:
        self._sessions_by_id[session.id] = session
        self._sessions_by_token[session.refresh_token] = session

    @override
    async def update(self, session: Session) -> None:
        if self._sessions_by_token.get(session.refresh_token) is None:
            raise SessionNotFound()
        self._sessions_by_id.update({session.id: session})
        self._sessions_by_token.update({session.refresh_token: session})

    @override
    async def search(self, refresh_token: SessionRefreshToken) -> Optional[Session]:
        return Optional.from_nullable(self._sessions_by_token.get(refresh_token))

    @override
    async def matching(self, criteria: Criteria) -> Sessions:
        return Sessions([session for session in self._sessions_by_id.values() if self._satisfies(session, criteria)])

    def _satisfies(self, session: Session, criteria: Criteria) -> bool:
        if isinstance(criteria, AndCriteria):
            return self._satisfies(session, criteria.left) and self._satisfies(session, criteria.right)
        if isinstance(criteria, OrCriteria):
            return self._satisfies(session, criteria.left) or self._satisfies(session, criteria.right)
        return all(self._satisfies_filter(session, filter_) for filter_ in criteria.filters)

    def _satisfies_filter(self, session: Session, filter_: Filter) -> bool:
        actual = str(session.to_primitives()[filter_.field_name()])
        expected = filter_.value.value
        if filter_.operator == Operator.EQUALS:
            return actual == expected
        if filter_.operator == Operator.NOT_EQUALS:
            return actual != expected
        if filter_.operator == Operator.CONTAINS:
            return expected in actual
        if filter_.operator == Operator.NOT_CONTAINS:
            return expected not in actual
        raise NotImplementedError(f"Unsupported operator: {filter_.operator}")
