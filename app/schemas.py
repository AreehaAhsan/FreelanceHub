
from pydantic import BaseModel, Field, field_validator
from typing import Optional


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=72)
    phone_number: Optional[str] = Field(default=None, max_length=30)
    country: str = Field(min_length=2, max_length=50)
    city: str = Field(min_length=2, max_length=50)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip().lower()
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Please provide a valid email address")
        return value

    @field_validator("full_name", "country", "city")
    @classmethod
    def strip_text(cls, value):
        return value.strip()

    @field_validator("phone_number")
    @classmethod
    def clean_phone(cls, value):
        if value is not None:
            value = value.strip()
            if not value:
                return None
        return value


class UserResponse(BaseModel):
    user_id: int
    full_name: str
    email: str
    phone_number: Optional[str] = None
    country: str
    city: str
    account_status: str
    role: str


class UserLogin(BaseModel):
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=1, max_length=72)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return value.strip().lower()

class ChangePassword(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)