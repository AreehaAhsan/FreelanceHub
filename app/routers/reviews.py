
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import ReviewCreate, ReviewResponse


router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)


# 1. CREATE A REVIEW
@router.post(
    "",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED
)
def create_review(
    review_data: ReviewCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    contract = (
        db.query(models.Contract)
        .join(models.Proposal)
        .join(models.Job)
        .filter(
            models.Contract.contract_id == review_data.contract_id
        )
        .first()
    )

    if not contract:
        raise HTTPException(
            status_code=404,
            detail="Contract not found"
        )

    job = contract.proposal.job
    freelancer_id = contract.proposal.freelancer_id

    if current_user.user_id not in (
        job.client_id,
        freelancer_id
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not a participant in this contract"
        )

    if contract.contract_status != "Completed":
        raise HTTPException(
            status_code=400,
            detail="Reviews can only be submitted for completed contracts"
        )

    if review_data.reviewee_id == current_user.user_id:
        raise HTTPException(
            status_code=400,
            detail="You cannot review yourself"
        )

    other_participant = (
        freelancer_id
        if current_user.user_id == job.client_id
        else job.client_id
    )

    if review_data.reviewee_id != other_participant:
        raise HTTPException(
            status_code=400,
            detail="You can only review the other contract participant"
        )

    existing_review = db.query(models.Review).filter(
        models.Review.contract_id == review_data.contract_id,
        models.Review.reviewer_id == current_user.user_id
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=400,
            detail="You have already reviewed this contract"
        )

    review = models.Review(
        contract_id=review_data.contract_id,
        reviewer_id=current_user.user_id,
        reviewee_id=review_data.reviewee_id,
        rating=review_data.rating,
        comment=review_data.comment
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    return review


# 2. LIST REVIEWS GIVEN BY THE CURRENT USER
@router.get(
    "/my",
    response_model=list[ReviewResponse]
)
def get_my_reviews(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    reviews = db.query(models.Review).filter(
        models.Review.reviewer_id == current_user.user_id
    ).all()

    return reviews


# 3. LIST REVIEWS RECEIVED BY THE CURRENT USER
@router.get(
    "/received",
    response_model=list[ReviewResponse]
)
def get_received_reviews(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    reviews = db.query(models.Review).filter(
        models.Review.reviewee_id == current_user.user_id
    ).all()

    return reviews


# 4. VIEW ONE REVIEW
@router.get(
    "/{review_id}",
    response_model=ReviewResponse
)
def get_review(
    review_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    review = db.query(models.Review).filter(
        models.Review.review_id == review_id,
        (
            (models.Review.reviewer_id == current_user.user_id) |
            (models.Review.reviewee_id == current_user.user_id)
        )
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    return review
