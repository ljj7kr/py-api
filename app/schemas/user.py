from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=3, max_length=255)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized_value = value.strip().lower()
        if (
            "@" not in normalized_value
            or normalized_value.startswith("@")
            or normalized_value.endswith("@")
        ):
            raise ValueError("올바른 이메일 형식이 아닙니다")
        return normalized_value


class UserUpdateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=3, max_length=255)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized_value = value.strip().lower()
        if (
            "@" not in normalized_value
            or normalized_value.startswith("@")
            or normalized_value.endswith("@")
        ):
            raise ValueError("올바른 이메일 형식이 아닙니다")
        return normalized_value


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginationResponse(BaseModel):
    page: int
    size: int
    total_elements: int
    total_pages: int
    has_next: bool
    has_previous: bool


class UserListResponse(BaseModel):
    items: list[UserResponse]
    pagination: PaginationResponse
