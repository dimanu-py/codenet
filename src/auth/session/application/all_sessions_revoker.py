from src.auth.session.domain.session_repository import SessionRepository
from src.shared.domain.clock import Clock
from src.shared.domain.criteria.criteria import Criteria
from src.shared.domain.criteria.filter import Filter, Filters
from src.shared.domain.criteria.operator import Operator


class AllSessionsRevoker:
    def __init__(self, repository: SessionRepository, clock: Clock) -> None:
        self._repository = repository
        self._clock = clock

    async def execute(self, account_id: str) -> None:
        sessions = await self._repository.matching(
            criteria=(
                Criteria(filters=Filters([Filter(field="account_id", operator=Operator.EQUALS, value=account_id)]))
            )
        )
        sessions.revoke(at=self._clock.now())
        for session in sessions:
            await self._repository.update(session)
