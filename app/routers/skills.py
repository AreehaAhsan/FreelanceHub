
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import (
    SkillCreate,
    SkillResponse,
    FreelancerSkillCreate,
    FreelancerSkillResponse,
)

router = APIRouter(
    prefix="/skills",
    tags=["Skills"]
)


# 1. ADD A SKILL TO THE PLATFORM
@router.post(
    "",
    response_model=SkillResponse,
    status_code=status.HTTP_201_CREATED
)
def create_skill(
    skill_data: SkillCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only administrators can create skills"
        )

    skill_name = skill_data.skill_name.strip()

    if not skill_name:
        raise HTTPException(status_code=400, detail="Skill name cannot be empty")

    existing_skill = db.query(models.Skill).filter(
        models.Skill.skill_name.ilike(skill_name)
    ).first()

    if existing_skill:
        raise HTTPException(status_code=400, detail="Skill already exists")

    new_skill = models.Skill(skill_name=skill_name)
    db.add(new_skill)
    db.commit()
    db.refresh(new_skill)

    return new_skill


# 2. VIEW ALL AVAILABLE SKILLS
@router.get("", response_model=list[SkillResponse])
def get_all_skills(db: Session = Depends(get_db)):
    return db.query(models.Skill).order_by(models.Skill.skill_name).all()


# 3. ADD A SKILL TO MY FREELANCER PROFILE
@router.post(
    "/me",
    response_model=FreelancerSkillResponse,
    status_code=status.HTTP_201_CREATED
)
def add_skill_to_my_profile(
    skill_data: FreelancerSkillCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.FreelancerProfile).filter(
        models.FreelancerProfile.freelancer_id == current_user.user_id
    ).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Create your freelancer profile first")

    skill = db.query(models.Skill).filter(
        models.Skill.skill_id == skill_data.skill_id
    ).first()

    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    existing = db.query(models.FreelancerSkill).filter(
        models.FreelancerSkill.freelancer_id == current_user.user_id,
        models.FreelancerSkill.skill_id == skill_data.skill_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Skill already added to your profile")

    new_freelancer_skill = models.FreelancerSkill(
        freelancer_id=current_user.user_id,
        skill_id=skill_data.skill_id,
        proficiency_level=skill_data.proficiency_level
    )

    db.add(new_freelancer_skill)
    db.commit()

    return {
        "skill_id": skill.skill_id,
        "skill_name": skill.skill_name,
        "proficiency_level": new_freelancer_skill.proficiency_level
    }


# 4. VIEW MY PROFILE SKILLS
@router.get("/me", response_model=list[FreelancerSkillResponse])
def get_my_skills(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    results = db.query(
        models.Skill.skill_id,
        models.Skill.skill_name,
        models.FreelancerSkill.proficiency_level
    ).join(
        models.FreelancerSkill,
        models.Skill.skill_id == models.FreelancerSkill.skill_id
    ).filter(
        models.FreelancerSkill.freelancer_id == current_user.user_id
    ).all()

    return [
        {
            "skill_id": result.skill_id,
            "skill_name": result.skill_name,
            "proficiency_level": result.proficiency_level
        }
        for result in results
    ]


# 5. REMOVE A SKILL FROM MY PROFILE
@router.delete("/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_skill_from_my_profile(
    skill_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    freelancer_skill = db.query(models.FreelancerSkill).filter(
        models.FreelancerSkill.freelancer_id == current_user.user_id,
        models.FreelancerSkill.skill_id == skill_id
    ).first()

    if not freelancer_skill:
        raise HTTPException(status_code=404, detail="Skill not found in your profile")

    db.delete(freelancer_skill)
    db.commit()
    return None
