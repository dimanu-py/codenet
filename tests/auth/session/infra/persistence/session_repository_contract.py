from expects import be_empty, be_none, be_true, equal, expect

from src.auth.session.domain.session import Session, SessionPrimitives
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.auth.session.domain.sessions import Sessions
from src.shared.domain.criteria.operator import Operator
from src.shared.domain.value_objects.optional import Optional
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.shared.domain.criteria.mothers.criteria_mother import CriteriaMother
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother


class SessionRepositoryContract:
    def repository(self) -> SessionRepository:
        raise NotImplementedError()

    async def test_should_save_and_find_stored_session(self, repository: SessionRepository) -> None:
        session = Session(**SessionPrimitivesMother.dummy())

        await repository.save(session)
        saved_session = await repository.search(session.refresh_token)

        expect(saved_session).to_not(be_none)
        expect(session).to(equal(saved_session.unwrap()))

    async def test_should_return_empty_when_session_is_not_stored(self, repository: SessionRepository) -> None:
        saved_session = await repository.search(SessionRefreshToken("any-refresh-token"))

        expect(saved_session).to(equal(Optional.empty()))

    async def test_should_update_existing_session(self, repository: SessionRepository) -> None:
        existing_session_primitives = SessionPrimitivesMother.dummy()
        await repository.save(Session(**existing_session_primitives))
        updated_session_primitives = SessionPrimitives(
            id=existing_session_primitives["id"],
            created_at=existing_session_primitives["created_at"],
            refresh_token=existing_session_primitives["refresh_token"],
            account_id=existing_session_primitives["account_id"],
            expires_at=existing_session_primitives["expires_at"],
            revoked_at=DatetimeUtcPrimitivesMother.future(),
            previous_session_id=existing_session_primitives["previous_session_id"],
        )
        updated_session = Session(**updated_session_primitives)

        await repository.update(updated_session)
        stored_session = await repository.search(SessionRefreshToken(updated_session_primitives["refresh_token"]))

        expect(stored_session).to_not(be_none)
        expect(updated_session).to(equal(stored_session.unwrap()))

    async def test_should_not_allow_to_update_non_existing_session(self, repository: SessionRepository) -> None:
        session_primitives = SessionPrimitivesMother.dummy()
        updated_session = Session(**session_primitives)

        await repository.update(updated_session)

        stored_session = await repository.search(SessionRefreshToken(session_primitives["refresh_token"]))
        expect(stored_session.is_empty()).to(be_true)

    async def test_should_match_an_existing_session_based_on_criteria(self, repository: SessionRepository) -> None:
        existing_session_primitives = SessionPrimitivesMother.dummy()
        await repository.save(Session(**existing_session_primitives))
        criteria = CriteriaMother.with_single_filter(
            field="account_id", operator=Operator.EQUALS, value=existing_session_primitives["account_id"]
        )

        searched_accounts = await repository.matching(criteria)

        expect(searched_accounts).to(equal(Sessions([Session(**existing_session_primitives)])))

    async def test_should_return_empty_list_if_no_sessions_match_criteria(self, repository: SessionRepository) -> None:
        criteria = CriteriaMother.empty()

        searched_accounts = await repository.matching(criteria)

        expect(searched_accounts).to(be_empty)
