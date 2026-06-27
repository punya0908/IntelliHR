from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.modules.auth.domain.models import UserDomainModel
from app.modules.auth.infrastructure.repositories_impl import SQLAlchemyUserRepository
from app.modules.auth.use_cases.register_user import RegisterUserUseCase
from app.modules.auth.use_cases.login_user import LoginUserUseCase
from app.modules.auth.api.schemas import (
    UserRegisterSchema,
    UserLoginSchema,
    TokenResponseSchema,
    UserResponseSchema
)
from app.core.security import get_current_user_claims

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_user_repository(db: Session = Depends(get_db)) -> SQLAlchemyUserRepository:
    return SQLAlchemyUserRepository(db)


@router.post("/register", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
def register_user(
    payload: UserRegisterSchema,
    repo: SQLAlchemyUserRepository = Depends(get_user_repository)
):
    """
    Registers a new account with the system.
    """
    use_case = RegisterUserUseCase(repo)
    domain_user = UserDomainModel(
        email=payload.email,
        hashed_password=payload.password,  # Plain text here; hashed in Use Case
        first_name=payload.first_name,
        last_name=payload.last_name,
        role=payload.role
    )
    return use_case.execute(domain_user)


@router.post("/login", response_model=TokenResponseSchema, status_code=status.HTTP_200_OK)
def login_user(
    payload: UserLoginSchema,
    repo: SQLAlchemyUserRepository = Depends(get_user_repository)
):
    """
    Exchanges corporate email and password credentials for a JWT access token.
    """
    use_case = LoginUserUseCase(repo)
    return use_case.execute(payload.email, payload.password)


@router.get("/me", status_code=status.HTTP_200_OK)
def get_current_user(
    claims: dict = Depends(get_current_user_claims)
):
    """
    Decodes active authorization headers, returning details for the currently logged in user context.
    """
    return {
        "id": claims.get("sub"),
        "email": claims.get("email"),
        "first_name": claims.get("first_name"),
        "last_name": claims.get("last_name"),
        "role": claims.get("role")
    }
