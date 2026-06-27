import uuid
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.modules.auth.domain.models import UserDomainModel
from app.modules.auth.infrastructure.db_models import User
from app.modules.auth.interfaces.repositories import IUserRepository


class SQLAlchemyUserRepository(IUserRepository):
    """
    SQLAlchemy implementation of the User repository.
    """

    def __init__(self, session: Session):
        self.session = session

    def _to_domain(self, db_user: User) -> UserDomainModel:
        return UserDomainModel.model_validate(db_user)

    def _to_db_dict(self, domain_user: UserDomainModel) -> dict:
        data = domain_user.model_dump()
        if "id" in data and data["id"] is None:
            data.pop("id")
        if "created_at" in data:
            data.pop("created_at")
        if "updated_at" in data:
            data.pop("updated_at")
        return data

    def get_by_id(self, user_id: uuid.UUID) -> Optional[UserDomainModel]:
        stmt = select(User).where(User.id == user_id)
        result = self.session.execute(stmt).scalar_one_or_none()
        return self._to_domain(result) if result else None

    def get_by_email(self, email: str) -> Optional[UserDomainModel]:
        stmt = select(User).where(User.email.ilike(email))
        result = self.session.execute(stmt).scalar_one_or_none()
        return self._to_domain(result) if result else None

    def add(self, user: UserDomainModel) -> UserDomainModel:
        db_data = self._to_db_dict(user)
        db_user = User(**db_data)
        self.session.add(db_user)
        self.session.commit()
        self.session.refresh(db_user)
        return self._to_domain(db_user)
