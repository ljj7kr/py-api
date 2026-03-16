from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import (
    UserCreateRequest,
    UserListResponse,
    UserResponse,
    UserUpdateRequest,
)
from app.services.user import UserService

router = APIRouter(prefix="/users", tags=["users"])
DbSession = Annotated[Session, Depends(get_db)]
UserId = Annotated[int, Path(gt=0, description="User ID")]
Page = Annotated[int, Query(ge=1, description="페이지 번호")]
Size = Annotated[int, Query(ge=1, le=100, description="페이지 크기")]


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create User",
)
def create_user(payload: UserCreateRequest, db: DbSession) -> UserResponse:
    service = UserService(db)
    return service.create_user(payload)


@router.get("/{user_id}", response_model=UserResponse, summary="Get User")
def get_user(user_id: UserId, db: DbSession) -> UserResponse:
    service = UserService(db)
    return service.get_user(user_id)


@router.get("", response_model=UserListResponse, summary="List Users")
def list_users(db: DbSession, page: Page = 1, size: Size = 20) -> UserListResponse:
    service = UserService(db)
    return service.list_users(page=page, size=size)


@router.put("/{user_id}", response_model=UserResponse, summary="Update User")
def update_user(user_id: UserId, payload: UserUpdateRequest, db: DbSession) -> UserResponse:
    service = UserService(db)
    return service.update_user(user_id, payload)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete User")
def delete_user(user_id: UserId, db: DbSession) -> None:
    service = UserService(db)
    service.delete_user(user_id)
