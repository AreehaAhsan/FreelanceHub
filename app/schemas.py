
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
from typing import Literal


class FreelancerProfileCreate(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    bio: Optional[str] = None
    hourly_rate: float = Field(gt=0)
    experience_level: Literal[
        "Beginner",
        "Intermediate",
        "Expert"
    ]


class FreelancerProfileUpdate(BaseModel):
    title: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )
    bio: Optional[str] = None
    hourly_rate: Optional[float] = Field(
        default=None,
        gt=0
    )
    experience_level: Optional[Literal[
        "Beginner",
        "Intermediate",
        "Expert"
    ]] = None
    availability_status: Optional[Literal[
        "Available",
        "Busy",
        "Offline"
    ]] = None


class FreelancerProfileResponse(BaseModel):
    freelancer_id: int
    title: str
    bio: Optional[str] = None
    hourly_rate: float
    experience_level: str
    availability_status: str

    class Config:
        from_attributes = True

class SkillCreate(BaseModel):
    skill_name: str = Field(min_length=2, max_length=100)


class SkillResponse(BaseModel):
    skill_id: int
    skill_name: str

    class Config:
        from_attributes = True


class FreelancerSkillCreate(BaseModel):
    skill_id: int
    proficiency_level: Literal["Beginner", "Intermediate", "Expert"]


class FreelancerSkillResponse(BaseModel):
    skill_id: int
    skill_name: str
    proficiency_level: str

from datetime import date
from typing import Literal


class JobCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=10)
    budget_type: Literal["Fixed", "Hourly"]
    budget: float = Field(gt=0)
    experience_level_required: Literal[
        "Beginner", "Intermediate", "Expert"
    ]
    deadline: date


class JobUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=150)
    description: Optional[str] = Field(default=None, min_length=10)
    budget_type: Optional[Literal["Fixed", "Hourly"]] = None
    budget: Optional[float] = Field(default=None, gt=0)
    experience_level_required: Optional[
        Literal["Beginner", "Intermediate", "Expert"]
    ] = None
    deadline: Optional[date] = None


class JobResponse(BaseModel):
    job_id: int
    client_id: int
    title: str
    description: str
    budget_type: str
    budget: float
    experience_level_required: str
    deadline: date
    job_status: str

    class Config:
        from_attributes = True

class ProposalCreate(BaseModel):
    job_id: int
    cover_letter: str = Field(min_length=20)
    proposed_amount: float = Field(gt=0)
    proposed_duration: int = Field(gt=0)


class ProposalResponse(BaseModel):
    proposal_id: int
    job_id: int
    freelancer_id: int
    cover_letter: str
    proposed_amount: float
    proposed_duration: int
    proposal_status: str

    class Config:
        from_attributes = True

# =========================================================
# CONTRACT SCHEMAS
# =========================================================

class ContractResponse(BaseModel):
    contract_id: int
    proposal_id: int
    start_date: date
    end_date: Optional[date] = None
    agreed_amount: float
    contract_status: Literal["Active", "Completed", "Cancelled"]

    class Config:
        from_attributes = True


class ContractStatusUpdate(BaseModel):
    contract_status: Literal["Active", "Completed", "Cancelled"]


# =========================================================
# PAYMENT SCHEMAS
# =========================================================

class PaymentCreate(BaseModel):
    contract_id: int
    amount: float = Field(gt=0)
    payment_method: Literal["Card", "Bank Transfer", "Wallet"]
    transaction_reference: Optional[str] = Field(
        default=None,
        max_length=100
    )


class PaymentResponse(BaseModel):
    payment_id: int
    contract_id: int
    amount: float
    payment_method: str
    payment_status: str
    transaction_reference: Optional[str] = None

    class Config:
        from_attributes = True


# =========================================================
# REVIEW SCHEMAS
# =========================================================

class ReviewCreate(BaseModel):
    contract_id: int
    reviewee_id: int
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None


class ReviewResponse(BaseModel):
    review_id: int
    contract_id: int
    reviewer_id: int
    reviewee_id: int
    rating: int
    comment: Optional[str] = None

    class Config:
        from_attributes = True
