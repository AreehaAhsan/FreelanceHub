import os

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app import models
from app.database import get_db
from app.schemas import UserCreate, UserResponse, UserLogin, ChangePassword
from app.security import hash_password, verify_password, create_access_token
from app.services.encryption import encrypt_data, decrypt_data
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):

    # Check whether the email already exists
    existing_user = db.query(models.User).filter(
        models.User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="An account with this email already exists"
        )

    # Check phone uniqueness by decrypting stored phone numbers.
    # Fernet generates different ciphertext each time, so comparing
    # encrypted values directly would not detect duplicate phone numbers.
    if user_data.phone_number:
        stored_phones = db.query(models.User.phone_number).filter(
            models.User.phone_number.isnot(None)
        ).all()

        for (stored_phone,) in stored_phones:
            if decrypt_data(stored_phone) == user_data.phone_number:
                raise HTTPException(
                    status_code=400,
                    detail="An account with this phone number already exists"
                )

    # Create the new user
    new_user = models.User(
        full_name=user_data.full_name,
        email=user_data.email,
        password=hash_password(user_data.password),
        phone_number=(
            encrypt_data(user_data.phone_number)
            if user_data.phone_number else None
        ),
        country=user_data.country,
        city=user_data.city
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not register user. Email or phone number may already exist."
        )

    # Return decrypted phone number, never the stored ciphertext
    return {
        "user_id": new_user.user_id,
        "full_name": new_user.full_name,
        "email": new_user.email,
        "phone_number": (
            decrypt_data(new_user.phone_number)
            if new_user.phone_number else None
        ),
        "country": new_user.country,
        "city": new_user.city,
        "account_status": new_user.account_status,
        "role": new_user.role
    }



@router.post("/login")
def login_user(
    login_data: UserLogin,
    response: Response,
    db: Session = Depends(get_db)
):
    # Find user by email
    user = db.query(models.User).filter(
        models.User.email == login_data.email
    ).first()

    # Use the same error for unknown email and incorrect password
    if not user or not verify_password(login_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Only active accounts can log in
    if user.account_status != "Active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is not active"
        )

    # Generate JWT
    access_token = create_access_token(
        user_id=user.user_id,
        role=user.role
    )

    # Read cookie security setting from .env
    cookie_secure = os.getenv("COOKIE_SECURE", "false").lower() == "true"

    # Store JWT in an HTTP-only cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=cookie_secure,
        samesite="strict",
        max_age=20 * 60,
        path="/"
    )

    return {
        "message": "Login successful",
        "user": {
            "user_id": user.user_id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role
        }
    }



@router.get("/me", response_model=UserResponse)
def get_my_account(
    current_user: models.User = Depends(get_current_user)
):
    return {
        "user_id": current_user.user_id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "phone_number": (
            decrypt_data(current_user.phone_number)
            if current_user.phone_number else None
        ),
        "country": current_user.country,
        "city": current_user.city,
        "account_status": current_user.account_status,
        "role": current_user.role
    }


@router.post("/logout")
def logout_user(response: Response):
    cookie_secure = os.getenv(
        "COOKIE_SECURE", "false"
    ).lower() == "true"

    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        secure=cookie_secure,
        samesite="strict"
    )

    return {
        "message": "Logout successful"
    }


@router.post("/change-password")
def change_password(
    password_data: ChangePassword,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify the current password
    if not verify_password(
        password_data.current_password,
        current_user.password
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    # Prevent setting the same password again
    if verify_password(
        password_data.new_password,
        current_user.password
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password"
        )

    # Hash and save the new password
    current_user.password = hash_password(password_data.new_password)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not update password"
        )

    return {
        "message": "Password changed successfully"
    }