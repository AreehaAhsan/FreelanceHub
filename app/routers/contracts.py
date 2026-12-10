
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import ContractResponse, ContractStatusUpdate


router = APIRouter(
    prefix="/contracts",
    tags=["Contracts"]
)


# 1. CREATE CONTRACT FROM AN ACCEPTED PROPOSAL
@router.post(
    "/from-proposal/{proposal_id}",
    response_model=ContractResponse,
    status_code=status.HTTP_201_CREATED
)
def create_contract(
    proposal_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    proposal = db.query(models.Proposal).filter(
        models.Proposal.proposal_id == proposal_id
    ).first()

    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")

    job = db.query(models.Job).filter(
        models.Job.job_id == proposal.job_id
    ).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.client_id != current_user.user_id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to create this contract"
        )

    if proposal.proposal_status != "Accepted":
        raise HTTPException(
            status_code=400,
            detail="Only accepted proposals can create contracts"
        )

    existing = db.query(models.Contract).filter(
        models.Contract.proposal_id == proposal_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Contract already exists for this proposal"
        )

    contract = models.Contract(
        proposal_id=proposal_id,
        start_date=date.today(),
        agreed_amount=proposal.proposed_amount,
        contract_status="Active"
    )

    db.add(contract)
    db.commit()
    db.refresh(contract)

    return contract


# 2. LIST CONTRACTS BELONGING TO THE CURRENT USER
@router.get(
    "",
    response_model=list[ContractResponse]
)
def get_my_contracts(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    contracts = (
        db.query(models.Contract)
        .join(models.Proposal)
        .join(models.Job)
        .filter(
            (models.Job.client_id == current_user.user_id) |
            (models.Proposal.freelancer_id == current_user.user_id)
        )
        .all()
    )

    return contracts


# 3. VIEW ONE CONTRACT
@router.get(
    "/{contract_id}",
    response_model=ContractResponse
)
def get_contract(
    contract_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    contract = (
        db.query(models.Contract)
        .join(models.Proposal)
        .join(models.Job)
        .filter(
            models.Contract.contract_id == contract_id,
            (
                (models.Job.client_id == current_user.user_id) |
                (models.Proposal.freelancer_id == current_user.user_id)
            )
        )
        .first()
    )

    if not contract:
        raise HTTPException(
            status_code=404,
            detail="Contract not found"
        )

    return contract


# 4. UPDATE CONTRACT STATUS
@router.patch(
    "/{contract_id}/status",
    response_model=ContractResponse
)
def update_contract_status(
    contract_id: int,
    status_data: ContractStatusUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    contract = (
        db.query(models.Contract)
        .join(models.Proposal)
        .join(models.Job)
        .filter(
            models.Contract.contract_id == contract_id,
            models.Job.client_id == current_user.user_id
        )
        .first()
    )

    if not contract:
        raise HTTPException(
            status_code=404,
            detail="Contract not found or you are not the job owner"
        )

    # Only Active contracts can change status.
    if contract.contract_status in ["Completed", "Cancelled"]:
        raise HTTPException(
            status_code=409,
            detail=f"This contract is already {contract.contract_status} and cannot be changed"
        )

    # Validate requested status.
    allowed_statuses = ["Active", "Completed", "Cancelled"]

    if status_data.contract_status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid contract status"
        )

    contract.contract_status = status_data.contract_status

    db.commit()
    db.refresh(contract)

    return contract
