from abc import ABC, abstractmethod

from src.mission.domain import Session


class SessionRepository(ABC):
    @abstractmethod
    def load(self) -> Session:
        raise NotImplementedError

    @abstractmethod
    def save(self, session: Session) -> None:
        raise NotImplementedError


class InMemorySessionRepository(SessionRepository):
    def __init__(self) -> None:
        self._session: Session | None = None

    def load(self) -> Session:
        if self._session is None:
            raise KeyError("No active session")
        return self._session

    def save(self, session: Session) -> None:
        self._session = session
