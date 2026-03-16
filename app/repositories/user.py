from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreateRequest, UserUpdateRequest


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, payload: UserCreateRequest) -> User:
        user = User(name=payload.name, email=payload.email)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        return self.db.scalar(statement)

    def list(self, page: int, size: int) -> tuple[list[User], int]:
        statement = select(User).order_by(User.id).offset((page - 1) * size).limit(size)
        count_statement = select(func.count()).select_from(User)
        users = list(self.db.scalars(statement))
        total = self.db.scalar(count_statement) or 0
        return users, total

    def update(self, user: User, payload: UserUpdateRequest) -> User:
        user.name = payload.name
        user.email = payload.email
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        self.db.delete(user)
        self.db.commit()
