from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenRead
from app.schemas.user import UserRead
from app.services.auth_service import authenticate_user, log_logout


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenRead)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenRead:
    user, token = authenticate_user(db, payload.email, payload.password)
    if user is None or token is None:
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    db.commit()
    return TokenRead(access_token=token, token_type="bearer", user=user)


@router.get("/me", response_model=UserRead)
def current_user(current_user: User = Depends(get_current_active_user)) -> UserRead:
    return current_user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> None:
    log_logout(db, current_user)
    db.commit()
