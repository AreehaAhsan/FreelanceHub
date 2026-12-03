
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    Numeric,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.database import Base


# =========================================================
# 1. USER
# =========================================================

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    full_name = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False, unique=True, index=True)
    password = Column(String(255), nullable=False)

    # Fernet ciphertext is longer than the original phone number.
    phone_number = Column(String(255), unique=True, nullable=True)

    country = Column(String(50), nullable=False)
    city = Column(String(50), nullable=False)

    registration_date = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )

    last_login = Column(DateTime, nullable=True)

    account_status = Column(
        String(20),
        nullable=False,
        default="Active"
    )

    role = Column(
        String(20),
        nullable=False,
        default="user"
    )

    __table_args__ = (
        CheckConstraint(
            "account_status IN ('Active', 'Suspended', 'Closed')",
            name="check_user_account_status"
        ),
        CheckConstraint(
            "role IN ('user', 'admin')",
            name="check_user_role"
        ),
    )

    # Relationships
    freelancer_profile = relationship(
        "FreelancerProfile",
        back_populates="user",
        uselist=False
    )

    posted_jobs = relationship(
        "Job",
        back_populates="client"
    )

    reviews_given = relationship(
        "Review",
        foreign_keys="Review.reviewer_id",
        back_populates="reviewer"
    )

    reviews_received = relationship(
        "Review",
        foreign_keys="Review.reviewee_id",
        back_populates="reviewee"
    )


# =========================================================
# 2. FREELANCER PROFILE
# =========================================================

class FreelancerProfile(Base):
    __tablename__ = "freelancer_profiles"

    freelancer_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        primary_key=True
    )

    title = Column(String(100), nullable=False)
    bio = Column(Text, nullable=True)

    hourly_rate = Column(Numeric(10, 2), nullable=False)

    experience_level = Column(String(20), nullable=False)

    availability_status = Column(
        String(20),
        nullable=False,
        default="Available"
    )

    __table_args__ = (
        CheckConstraint(
            "hourly_rate > 0",
            name="check_freelancer_hourly_rate"
        ),
        CheckConstraint(
            "experience_level IN ('Beginner', 'Intermediate', 'Expert')",
            name="check_freelancer_experience"
        ),
        CheckConstraint(
            "availability_status IN ('Available', 'Busy', 'Offline')",
            name="check_freelancer_availability"
        ),
    )

    # Relationships
    user = relationship(
        "User",
        back_populates="freelancer_profile"
    )

    skills = relationship(
        "FreelancerSkill",
        back_populates="freelancer"
    )

    proposals = relationship(
        "Proposal",
        back_populates="freelancer"
    )


# =========================================================
# 3. SKILL
# =========================================================

class Skill(Base):
    __tablename__ = "skills"

    skill_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    skill_name = Column(
        String(100),
        nullable=False,
        unique=True
    )

    freelancer_skills = relationship(
        "FreelancerSkill",
        back_populates="skill"
    )


# =========================================================
# 4. FREELANCER SKILL
# =========================================================

class FreelancerSkill(Base):
    __tablename__ = "freelancer_skills"

    freelancer_id = Column(
        Integer,
        ForeignKey("freelancer_profiles.freelancer_id"),
        primary_key=True
    )

    skill_id = Column(
        Integer,
        ForeignKey("skills.skill_id"),
        primary_key=True
    )

    proficiency_level = Column(String(20), nullable=False)

    __table_args__ = (
        CheckConstraint(
            "proficiency_level IN ('Beginner', 'Intermediate', 'Expert')",
            name="check_skill_proficiency"
        ),
    )

    # Relationships
    freelancer = relationship(
        "FreelancerProfile",
        back_populates="skills"
    )

    skill = relationship(
        "Skill",
        back_populates="freelancer_skills"
    )


# =========================================================
# 5. JOB
# =========================================================

class Job(Base):
    __tablename__ = "jobs"

    job_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    client_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)

    budget_type = Column(String(20), nullable=False)
    budget = Column(Numeric(10, 2), nullable=False)

    experience_level_required = Column(
        String(20),
        nullable=False
    )

    deadline = Column(Date, nullable=False)

    job_status = Column(
        String(20),
        nullable=False,
        default="Open"
    )

    posted_at = Column(
        DateTime,
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "budget_type IN ('Fixed', 'Hourly')",
            name="check_job_budget_type"
        ),
        CheckConstraint(
            "budget > 0",
            name="check_job_budget"
        ),
        CheckConstraint(
            "experience_level_required IN ('Beginner', 'Intermediate', 'Expert')",
            name="check_job_experience"
        ),
        CheckConstraint(
            "job_status IN ('Open', 'In Progress', 'Completed', 'Cancelled')",
            name="check_job_status"
        ),
    )

    # Relationships
    client = relationship(
        "User",
        back_populates="posted_jobs"
    )

    categories = relationship(
        "JobCategory",
        back_populates="job"
    )

    proposals = relationship(
        "Proposal",
        back_populates="job"
    )


# =========================================================
# 6. CATEGORY
# =========================================================

class Category(Base):
    __tablename__ = "categories"

    category_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    category_name = Column(
        String(100),
        nullable=False,
        unique=True
    )

    jobs = relationship(
        "JobCategory",
        back_populates="category"
    )


# =========================================================
# 7. JOB CATEGORY
# =========================================================

class JobCategory(Base):
    __tablename__ = "job_categories"

    job_id = Column(
        Integer,
        ForeignKey("jobs.job_id"),
        primary_key=True
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.category_id"),
        primary_key=True
    )

    # Relationships
    job = relationship(
        "Job",
        back_populates="categories"
    )

    category = relationship(
        "Category",
        back_populates="jobs"
    )


# =========================================================
# 8. PROPOSAL
# =========================================================

class Proposal(Base):
    __tablename__ = "proposals"

    proposal_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    job_id = Column(
        Integer,
        ForeignKey("jobs.job_id"),
        nullable=False
    )

    freelancer_id = Column(
        Integer,
        ForeignKey("freelancer_profiles.freelancer_id"),
        nullable=False
    )

    cover_letter = Column(Text, nullable=False)

    proposed_amount = Column(Numeric(10, 2), nullable=False)
    proposed_duration = Column(Integer, nullable=False)

    proposal_status = Column(
        String(20),
        nullable=False,
        default="Pending"
    )

    submitted_at = Column(
        DateTime,
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "proposed_amount > 0",
            name="check_proposal_amount"
        ),
        CheckConstraint(
            "proposed_duration > 0",
            name="check_proposal_duration"
        ),
        CheckConstraint(
            "proposal_status IN ('Pending', 'Accepted', 'Rejected')",
            name="check_proposal_status"
        ),
    )

    # Relationships
    job = relationship(
        "Job",
        back_populates="proposals"
    )

    freelancer = relationship(
        "FreelancerProfile",
        back_populates="proposals"
    )

    contract = relationship(
        "Contract",
        back_populates="proposal",
        uselist=False
    )


# =========================================================
# 9. CONTRACT
# =========================================================

class Contract(Base):
    __tablename__ = "contracts"

    contract_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    proposal_id = Column(
        Integer,
        ForeignKey("proposals.proposal_id"),
        nullable=False,
        unique=True
    )

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)

    agreed_amount = Column(Numeric(10, 2), nullable=False)

    contract_status = Column(
        String(20),
        nullable=False,
        default="Active"
    )

    __table_args__ = (
        CheckConstraint(
            "agreed_amount > 0",
            name="check_contract_amount"
        ),
        CheckConstraint(
            "end_date IS NULL OR end_date > start_date",
            name="check_contract_dates"
        ),
        CheckConstraint(
            "contract_status IN ('Active', 'Completed', 'Cancelled')",
            name="check_contract_status"
        ),
    )

    # Relationships
    proposal = relationship(
        "Proposal",
        back_populates="contract"
    )

    payments = relationship(
        "Payment",
        back_populates="contract"
    )

    reviews = relationship(
        "Review",
        back_populates="contract"
    )


# =========================================================
# 10. PAYMENT
# =========================================================

class Payment(Base):
    __tablename__ = "payments"

    payment_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    contract_id = Column(
        Integer,
        ForeignKey("contracts.contract_id"),
        nullable=False
    )

    amount = Column(Numeric(10, 2), nullable=False)

    payment_date = Column(
        DateTime,
        server_default=func.now()
    )

    payment_method = Column(String(30), nullable=False)

    payment_status = Column(
        String(20),
        nullable=False,
        default="Pending"
    )

    transaction_reference = Column(
        String(100),
        unique=True,
        nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="check_payment_amount"
        ),
        CheckConstraint(
            "payment_method IN ('Card', 'Bank Transfer', 'Wallet')",
            name="check_payment_method"
        ),
        CheckConstraint(
            "payment_status IN ('Pending', 'Completed', 'Failed')",
            name="check_payment_status"
        ),
    )

    contract = relationship(
        "Contract",
        back_populates="payments"
    )


# =========================================================
# 11. REVIEW
# =========================================================

class Review(Base):
    __tablename__ = "reviews"

    review_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    contract_id = Column(
        Integer,
        ForeignKey("contracts.contract_id"),
        nullable=False
    )

    reviewer_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    reviewee_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    rating = Column(Integer, nullable=False)

    comment = Column(Text, nullable=True)

    review_date = Column(
        DateTime,
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "rating BETWEEN 1 AND 5",
            name="check_review_rating"
        ),
        CheckConstraint(
            "reviewer_id <> reviewee_id",
            name="check_review_different_users"
        ),
        UniqueConstraint(
            "contract_id",
            "reviewer_id",
            name="unique_contract_reviewer"
        ),
    )

    # Relationships
    contract = relationship(
        "Contract",
        back_populates="reviews"
    )

    reviewer = relationship(
        "User",
        foreign_keys=[reviewer_id],
        back_populates="reviews_given"
    )

    reviewee = relationship(
        "User",
        foreign_keys=[reviewee_id],
        back_populates="reviews_received"
    )
