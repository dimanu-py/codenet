from src.shared.domain.exceptions.domain_error import NotFoundError


class SessionNotFound(NotFoundError):
    def __init__(self) -> None:
        super().__init__(message="Session not found")
