import uuid
from abc import ABC, abstractmethod
from typing import Optional
from app.modules.auth.domain.models import UserDomainModel


class IUserRepository(ABC):
    """
    Interface definition for User accounts database access.
    """

    @abstractmethod
    def get_by_id(self, user_id: uuid.UUID) -> Optional[UserDomainModel]:
        """
        Retrieves a user by their UUID.
        """
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[UserDomainModel]:
        """
        Retrieves a user by their registered email address.
        """
        pass

    @abstractmethod
    def add(self, user: UserDomainModel) -> UserDomainModel:
        """
        Adds a new user record to the database.
        """
        pass
