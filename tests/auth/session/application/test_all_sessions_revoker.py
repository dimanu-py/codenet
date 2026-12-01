import pytest
from expects import be_true, contain, equal, expect

from src.auth.session.application.all_sessions_revoker import AllSessionsRevoker
from src.auth.session.domain.session import Session, SessionPrimitives
from src.shared.domain.criteria.operator import Operator
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.auth.session.infra.persistence.in_memory_session_repository import InMemorySessionRepository
from tests.shared.domain.criteria.mothers.criteria_mother import CriteriaMother
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother
from tests.shared.infra.mock_clock import MockClock


@pytest.mark.unit
class TestAllSessionsRevoker:
    def setup_method(self) -> None:
        self._repository = InMemorySessionRepository()
        self._clock = MockClock()
        self._revoker = AllSessionsRevoker(repository=self._repository, clock=self._clock)

    async def test_should_revoke_all_sessions_matching_account(self) -> None:
        self._clock.should_generate(DatetimeUtcPrimitivesMother.dummy())
        active_session = SessionPrimitivesMother.active()
        await self._given_a_session_exists(active_session)

        await self._revoker.execute(account_id=active_session["account_id"])

        revoked_sessions = await self._repository.matching(
            CriteriaMother.with_single_filter(
                field="account_id", operator=Operator.EQUALS, value=active_session["account_id"]
            )
        )
        expect(len(revoked_sessions)).to(equal(1))
        expect(revoked_sessions[0].is_revoked()).to(be_true)

    async def test_should_revoke_only_sessions_for_the_given_account(self) -> None:
        self._clock.should_generate(DatetimeUtcPrimitivesMother.dummy())
        active_session = SessionPrimitivesMother.active()
        await self._given_a_session_exists(active_session)
        other_account_session = SessionPrimitivesMother.active()
        await self._given_a_session_exists(other_account_session)

        await self._revoker.execute(account_id=active_session["account_id"])

        revoked_sessions = await self._repository.matching(
            CriteriaMother.with_single_filter(
                field="account_id", operator=Operator.EQUALS, value=active_session["account_id"]
            )
        )
        expect(len(revoked_sessions)).to(equal(1))
        expect(list(revoked_sessions)).to_not(contain(Session(**other_account_session)))

    async def _given_a_session_exists(self, session: SessionPrimitives) -> None:
        await self._repository.save(Session(**session))
