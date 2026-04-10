from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

PHONE_REGEX = r"^\+?[1-9]\d{7,14}$"
UserType = Literal["admin", "client"]


def _normalize_required_text(value: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValueError("must not be empty")
    return normalized


def _normalize_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    return normalized or None


class UserBase(BaseModel):
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    email: EmailStr
    phone: str = Field(pattern=PHONE_REGEX)
    city: str | None = None
    age: int = Field(gt=0)
    type: UserType

    @field_validator("first_name", "last_name")
    @classmethod
    def names_must_not_be_blank(cls, value: str) -> str:
        return _normalize_required_text(value)

    @field_validator("city")
    @classmethod
    def normalize_city(cls, value: str | None) -> str | None:
        return _normalize_optional_text(value)


class UserCreate(UserBase):
    password: str = Field(min_length=8)


class UserUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1)
    last_name: str | None = Field(default=None, min_length=1)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, pattern=PHONE_REGEX)
    city: str | None = None
    age: int | None = Field(default=None, gt=0)
    type: UserType | None = None
    password: str | None = Field(default=None, min_length=8)

    @field_validator("first_name", "last_name")
    @classmethod
    def optional_names_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _normalize_required_text(value)

    @field_validator("city")
    @classmethod
    def normalize_optional_city(cls, value: str | None) -> str | None:
        return _normalize_optional_text(value)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class UserOut(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    city: str | None = None
    age: int
    type: UserType

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
