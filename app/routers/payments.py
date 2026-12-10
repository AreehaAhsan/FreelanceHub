
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import PaymentCreate, PaymentResponse


router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)


# 1. CREATE A PAYMENT RECORD
@router.post(
    "",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_payment(
    payment_data: PaymentCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    contract = (
        db.query(models.Contract)
        .join(models.Proposal)
        .join(models.Job)
        .filter(
            models.Contract.contract_id == payment_data.contract_id
        )
        .first()
    )

    if not contract:
        raise HTTPException(
            status_code=404,
            detail="Contract not found"
        )

    job = contract.proposal.job

    if job.client_id != current_user.user_id:
        raise HTTPException(
            status_code=403,
            detail="Only the job owner can create payment records"
        )

    # Payments are allowed for Active and Completed contracts.
    # Cancelled contracts cannot receive payment records.
    if contract.contract_status not in ["Active", "Completed"]:
        raise HTTPException(
            status_code=400,
            detail="Payments can only be recorded for active or completed contracts"
        )

    payment = models.Payment(
        contract_id=payment_data.contract_id,
        amount=payment_data.amount,
        payment_method=payment_data.payment_method,
        payment_status="Pending",
        transaction_reference=payment_data.transaction_reference
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return payment


# 2. LIST PAYMENTS BELONGING TO THE CURRENT USER
@router.get(
    "",
    response_model=list[PaymentResponse]
)
def get_my_payments(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    payments = (
        db.query(models.Payment)
        .join(models.Contract)
        .join(models.Proposal)
        .join(models.Job)
        .filter(
            (models.Job.client_id == current_user.user_id) |
            (models.Proposal.freelancer_id == current_user.user_id)
        )
        .all()
    )

    return payments


# 3. VIEW ONE PAYMENT
@router.get(
    "/{payment_id}",
    response_model=PaymentResponse
)
def get_payment(
    payment_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    payment = (
        db.query(models.Payment)
        .join(models.Contract)
        .join(models.Proposal)
        .join(models.Job)
        .filter(
            models.Payment.payment_id == payment_id,
            (
                (models.Job.client_id == current_user.user_id) |
                (models.Proposal.freelancer_id == current_user.user_id)
            )
        )
        .first()
    )

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    return payment
