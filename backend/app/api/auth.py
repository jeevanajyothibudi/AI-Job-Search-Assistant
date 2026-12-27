
import logging

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Request,
    status
)
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User

from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    TokenResponse,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    MessageResponse
)

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.core.rate_limiter import limiter

from app.services.password_reset_service import (
    generate_reset_token,
    hash_reset_token,
    get_reset_token_expiry,
    is_reset_token_expired
)

from app.services.password_reset_delivery import (
    deliver_password_reset_email
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# User Registration
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    hashed_password = hash_password(user.password)

    new_user = User(
        full_name=user.full_name,
        email=user.email,
        password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# User Login
@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def login_user(
    request: Request,
    user_credentials: UserLogin,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == user_credentials.email
    ).first()

    if not user or not verify_password(
        user_credentials.password,
        user.password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "token_version": user.token_version
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# Forgot Password
@router.post(
    "/forgot-password",
    response_model=MessageResponse
)
@limiter.limit("3/hour")
def forgot_password(
    request: Request,
    payload: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    generic_response = {
        "message": (
            "If an account exists with this email, "
            "a password reset link will be sent."
        )
    }

    user = db.query(User).filter(
        User.email == payload.email
    ).with_for_update().first()

    if not user:
        return generic_response

    # Avoid repeated emails while a reset token is active
    if (
        user.password_reset_token_hash
        and not is_reset_token_expired(
            user.password_reset_expires_at
        )
    ):
        return generic_response

    token = generate_reset_token()

    user.password_reset_token_hash = hash_reset_token(
        token
    )

    user.password_reset_expires_at = (
        get_reset_token_expiry()
    )

    recipient_email = user.email

    db.commit()

    background_tasks.add_task(
        deliver_password_reset_email,
        recipient_email,
        token
    )
    return generic_response


# Reset Password
@router.post(
    "/reset-password",
    response_model=MessageResponse
)
@limiter.limit("5/minute")
def reset_password(
    request: Request,
    payload: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    token_hash = hash_reset_token(payload.token)

    user = db.query(User).filter(
        User.password_reset_token_hash == token_hash
    ).with_for_update().first()

    if not user or is_reset_token_expired(
        user.password_reset_expires_at
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired reset token"
        )

    user.password = hash_password(
        payload.new_password
    )

    # Invalidate the reset token
    user.password_reset_token_hash = None
    user.password_reset_expires_at = None

    # Invalidate previous login sessions
    user.token_version += 1

    db.commit()

    return {
        "message": (
            "Password reset successfully. "
            "Please log in with your new password."
        )
    }


# Get Logged-in User Details
@router.get("/me", response_model=UserResponse)
def get_user_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user
