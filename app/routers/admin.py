
from fastapi import APIRouter, Depends

from app import models
from app.dependencies import require_admin

router = APIRouter(
    prefix="/admin",
    tags=["Administration"]
)


@router.get("/dashboard")
def admin_dashboard(
    admin: models.User = Depends(require_admin)
):
    return {
        "message": "Welcome to the administrator dashboard",
        "admin_id": admin.user_id,
        "admin_email": admin.email,
        "role": admin.role
    }
