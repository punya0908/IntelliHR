from app.modules.auth.domain.models import UserDomainModel
from app.modules.auth.interfaces.repositories import IUserRepository
from app.core.security import hash_password
from app.core.exceptions import ValidationException


class RegisterUserUseCase:
    """
    Orchestrates user account creation. Hashes user password.
    """
    def __init__(self, repository: IUserRepository):
        self.repository = repository

    def execute(self, user_data: UserDomainModel) -> UserDomainModel:
        # Check if user already exists
        existing = self.repository.get_by_email(user_data.email)
        if existing:
            raise ValidationException(
                message=f"An account with email {user_data.email} already exists.",
                details={"email": "Email already in use"}
            )

        # Hash password in domain model
        hashed = hash_password(user_data.hashed_password)
        user_data.hashed_password = hashed

        return self.repository.add(user_data)
