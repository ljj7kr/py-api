from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.repositories.user import UserRepository
from app.schemas.user import (
    PaginationResponse,
    UserCreateRequest,
    UserListResponse,
    UserResponse,
    UserUpdateRequest,
)


class UserService:
    def __init__(self, db: Session) -> None:
        self.user_repository = UserRepository(db)

    def create_user(self, payload: UserCreateRequest) -> UserResponse:
        self._ensure_email_is_unique(payload.email)
        user = self.user_repository.create(payload)
        return UserResponse.model_validate(user)

    def get_user(self, user_id: int) -> UserResponse:
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise AppException(
                message="사용자를 찾을 수 없습니다",
                code="USER_NOT_FOUND",
                status_code=404,
            )
        return UserResponse.model_validate(user)

    def list_users(self, page: int, size: int) -> UserListResponse:
        users, total = self.user_repository.list(page=page, size=size)
        total_pages = (total + size - 1) // size if total > 0 else 0
        return UserListResponse(
            items=[UserResponse.model_validate(user) for user in users],
            pagination=PaginationResponse(
                page=page,
                size=size,
                total_elements=total,
                total_pages=total_pages,
                has_next=page < total_pages,
                has_previous=page > 1 and total_pages > 0,
            ),
        )

    def update_user(self, user_id: int, payload: UserUpdateRequest) -> UserResponse:
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise AppException(
                message="사용자를 찾을 수 없습니다",
                code="USER_NOT_FOUND",
                status_code=404,
            )

        self._ensure_email_is_unique(payload.email, user_id=user_id)
        updated_user = self.user_repository.update(user, payload)
        return UserResponse.model_validate(updated_user)

    def delete_user(self, user_id: int) -> None:
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise AppException(
                message="사용자를 찾을 수 없습니다",
                code="USER_NOT_FOUND",
                status_code=404,
            )
        self.user_repository.delete(user)

    def _ensure_email_is_unique(self, email: str, user_id: int | None = None) -> None:
        existing_user = self.user_repository.get_by_email(email)
        if existing_user is None:
            return
        if user_id is not None and existing_user.id == user_id:
            return
        raise AppException(
            message="이미 사용 중인 이메일입니다",
            code="USER_EMAIL_CONFLICT",
            status_code=409,
        )
