
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import JobCreate, JobUpdate, JobResponse

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"]
)


# 1. CREATE A JOB
@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED
)
def create_job(
    job_data: JobCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_job = models.Job(
        client_id=current_user.user_id,
        title=job_data.title,
        description=job_data.description,
        budget_type=job_data.budget_type,
        budget=job_data.budget,
        experience_level_required=job_data.experience_level_required,
        deadline=job_data.deadline
    )

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    return new_job


# 2. BROWSE ALL JOBS
@router.get("", response_model=list[JobResponse])
def get_all_jobs(db: Session = Depends(get_db)):
    return db.query(models.Job).order_by(
        models.Job.posted_at.desc()
    ).all()


# 3. VIEW ONE JOB
@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    job = db.query(models.Job).filter(
        models.Job.job_id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return job


# 4. VIEW MY POSTED JOBS
@router.get("/my/jobs", response_model=list[JobResponse])
def get_my_jobs(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(models.Job).filter(
        models.Job.client_id == current_user.user_id
    ).order_by(models.Job.posted_at.desc()).all()


# 5. UPDATE MY JOB
@router.put("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    job_data: JobUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    job = db.query(models.Job).filter(
        models.Job.job_id == job_id
    ).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.client_id != current_user.user_id:
        raise HTTPException(
            status_code=403,
            detail="You can only update your own jobs"
        )

    update_data = job_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if value is None:
            raise HTTPException(
                status_code=400,
                detail=f"{field} cannot be null"
            )
        setattr(job, field, value)

    db.commit()
    db.refresh(job)

    return job


# 6. CANCEL MY JOB
@router.patch("/{job_id}/cancel", response_model=JobResponse)
def cancel_job(
    job_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    job = db.query(models.Job).filter(
        models.Job.job_id == job_id
    ).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.client_id != current_user.user_id:
        raise HTTPException(
            status_code=403,
            detail="You can only cancel your own jobs"
        )

    if job.job_status != "Open":
        raise HTTPException(
            status_code=400,
            detail="Only open jobs can be cancelled"
        )

    job.job_status = "Cancelled"
    db.commit()
    db.refresh(job)

    return job
