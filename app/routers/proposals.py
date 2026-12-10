
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import ProposalCreate, ProposalResponse

router = APIRouter(
    prefix="/proposals",
    tags=["Proposals"]
)


# 1. SUBMIT A PROPOSAL
@router.post(
    "",
    response_model=ProposalResponse,
    status_code=status.HTTP_201_CREATED
)
def create_proposal(
    proposal_data: ProposalCreate,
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

    job = db.query(models.Job).filter(
        models.Job.job_id == proposal_data.job_id
    ).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.job_status != "Open":
        raise HTTPException(
            status_code=400,
            detail="This job is not open for proposals"
        )

    if job.client_id == current_user.user_id:
        raise HTTPException(
            status_code=400,
            detail="You cannot apply to your own job"
        )

    existing = db.query(models.Proposal).filter(
        models.Proposal.job_id == proposal_data.job_id,
        models.Proposal.freelancer_id == current_user.user_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="You have already applied to this job"
        )

    new_proposal = models.Proposal(
        job_id=proposal_data.job_id,
        freelancer_id=current_user.user_id,
        cover_letter=proposal_data.cover_letter,
        proposed_amount=proposal_data.proposed_amount,
        proposed_duration=proposal_data.proposed_duration
    )

    db.add(new_proposal)
    db.commit()
    db.refresh(new_proposal)

    return new_proposal


# 2. VIEW MY SUBMITTED PROPOSALS
@router.get("/my", response_model=list[ProposalResponse])
def get_my_proposals(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(models.Proposal).filter(
        models.Proposal.freelancer_id == current_user.user_id
    ).order_by(models.Proposal.submitted_at.desc()).all()


# 3. VIEW PROPOSALS FOR MY JOBS
@router.get("/received", response_model=list[ProposalResponse])
def get_received_proposals(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(models.Proposal).join(
        models.Job,
        models.Proposal.job_id == models.Job.job_id
    ).filter(
        models.Job.client_id == current_user.user_id
    ).order_by(models.Proposal.submitted_at.desc()).all()


# 4. ACCEPT A PROPOSAL AND AUTOMATICALLY CREATE CONTRACT
@router.patch("/{proposal_id}/accept", response_model=ProposalResponse)
def accept_proposal(
    proposal_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        proposal = db.query(models.Proposal).filter(
            models.Proposal.proposal_id == proposal_id
        ).first()

        if not proposal:
            raise HTTPException(
                status_code=404,
                detail="Proposal not found"
            )

        # Lock the job to prevent simultaneous acceptances.
        job = db.query(models.Job).filter(
            models.Job.job_id == proposal.job_id
        ).with_for_update().first()

        if not job:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )

        if job.client_id != current_user.user_id:
            raise HTTPException(
                status_code=403,
                detail="You can only accept proposals for your own jobs"
            )

        if proposal.proposal_status != "Pending":
            raise HTTPException(
                status_code=400,
                detail="Proposal is not pending"
            )

        # Prevent a second accepted proposal.
        existing_accepted = db.query(models.Proposal).filter(
            models.Proposal.job_id == proposal.job_id,
            models.Proposal.proposal_status == "Accepted",
            models.Proposal.proposal_id != proposal.proposal_id
        ).first()

        if existing_accepted:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Job already has an accepted proposal "
                    f"(Proposal #{existing_accepted.proposal_id})"
                )
            )

        # Prevent duplicate contracts.
        existing_contract = db.query(models.Contract).filter(
            models.Contract.proposal_id == proposal.proposal_id
        ).first()

        if existing_contract:
            raise HTTPException(
                status_code=409,
                detail="A contract already exists for this proposal"
            )

        # Accept the selected proposal.
        proposal.proposal_status = "Accepted"

        # Reject other pending proposals for this job.
        db.query(models.Proposal).filter(
            models.Proposal.job_id == proposal.job_id,
            models.Proposal.proposal_id != proposal.proposal_id,
            models.Proposal.proposal_status == "Pending"
        ).update(
            {"proposal_status": "Rejected"},
            synchronize_session=False
        )

        # Automatically create the contract.
        contract = models.Contract(
            proposal_id=proposal.proposal_id,
            start_date=date.today(),
            agreed_amount=proposal.proposed_amount,
            contract_status="Active"
        )

        db.add(contract)

        # Save proposal status and contract together.
        db.commit()
        db.refresh(proposal)

        return proposal

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise


# 5. REJECT A PROPOSAL
@router.patch("/{proposal_id}/reject", response_model=ProposalResponse)
def reject_proposal(
    proposal_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    proposal = db.query(models.Proposal).filter(
        models.Proposal.proposal_id == proposal_id
    ).first()

    if not proposal:
        raise HTTPException(
            status_code=404,
            detail="Proposal not found"
        )

    job = db.query(models.Job).filter(
        models.Job.job_id == proposal.job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    if job.client_id != current_user.user_id:
        raise HTTPException(
            status_code=403,
            detail="You can only reject proposals for your own jobs"
        )

    if proposal.proposal_status != "Pending":
        raise HTTPException(
            status_code=400,
            detail="Proposal is not pending"
        )

    proposal.proposal_status = "Rejected"

    db.commit()
    db.refresh(proposal)

    return proposal
