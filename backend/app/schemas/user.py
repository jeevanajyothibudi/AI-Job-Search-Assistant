
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator
)


def validate_password_length(password: str) -> str:
    if len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters"
        )

    if len(password.encode("utf-8")) > 72:
        raise ValueError(
            "Password must not exceed 72 bytes"
        )

    return password


class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return validate_password_length(value)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


# Forgot password request
class ForgotPasswordRequest(BaseModel):
    email: EmailStr


# Reset password request
class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=43, max_length=43)
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, value: str) -> str:
        return validate_password_length(value)


# Common message response
class MessageResponse(BaseModel):
    message: str
