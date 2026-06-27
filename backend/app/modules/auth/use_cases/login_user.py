from app.modules.auth.interfaces.repositories import IUserRepository
from app.core.security import verify_password, create_access_token
from app.core.exceptions import AuthenticationException


class LoginUserUseCase:
    """
    Validates user credentials and issues JWT access tokens.
    """
    def __init__(self, repository: IUserRepository):
        self.repository = repository

    def execute(self, email: str, password: str) -> dict:
        user = self.repository.get_by_email(email)
        if not user or not user.is_active:
            raise AuthenticationException("Invalid email or password.")

        if not verify_password(password, user.hashed_password):
            raise AuthenticationException("Invalid email or password.")

        # Generate JWT Token Claims
        claims = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role,
            "first_name": user.first_name,
            "last_name": user.last_name
        }
        token = create_access_token(data=claims)

        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role
            }
        }
