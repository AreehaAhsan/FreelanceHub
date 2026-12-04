
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import (
    FreelancerProfileCreate,
    FreelancerProfileUpdate,
    FreelancerProfileResponse,
)

router = APIRouter(
    prefix="/freelancers",
    tags=["Freelancers"]
)


# 1. CREATE FREELANCER PROFILE
@router.post(
    "/profile",
    response_model=FreelancerProfileResponse,
    status_code=status.HTTP_201_CREATED
)
def create_freelancer_profile(
    profile_data: FreelancerProfileCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing_profile = db.query(models.FreelancerProfile).filter(
        models.FreelancerProfile.freelancer_id == current_user.user_id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=400,
            detail="Freelancer profile already exists"
        )

    new_profile = models.FreelancerProfile(
        freelancer_id=current_user.user_id,
        title=profile_data.title,
        bio=profile_data.bio,
        hourly_rate=profile_data.hourly_rate,
        experience_level=profile_data.experience_level
    )

    db.add(new_profile)
    db.commit()
    db.refresh(new_profile)

    return new_profile


# 2. BROWSE ALL FREELANCERS
@router.get(
    "",
    response_model=list[FreelancerProfileResponse]
)
def get_all_freelancers(
    db: Session = Depends(get_db)
):
    freelancers = db.query(models.FreelancerProfile).all()
    return freelancers


# 3. VIEW ONE FREELANCER
@router.get(
    "/{freelancer_id}",
    response_model=FreelancerProfileResponse
)
def get_freelancer(
    freelancer_id: int,
    db: Session = Depends(get_db)
):
    freelancer = db.query(models.FreelancerProfile).filter(
        models.FreelancerProfile.freelancer_id == freelancer_id
    ).first()

    if not freelancer:
        raise HTTPException(
            status_code=404,
            detail="Freelancer profile not found"
        )

    return freelancer


# 4. UPDATE MY FREELANCER PROFILE
@router.put(
    "/me",
    response_model=FreelancerProfileResponse
)
def update_my_profile(
    profile_data: FreelancerProfileUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.FreelancerProfile).filter(
        models.FreelancerProfile.freelancer_id == current_user.user_id
    ).first()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Freelancer profile not found"
        )

    update_data = profile_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if value is None and field != "bio":
            raise HTTPException(
                status_code=400,
                detail=f"{field} cannot be null"
            )

        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return profile
