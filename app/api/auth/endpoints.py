# backend/app/api/auth/endpoints.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from ...database.session import getdb
from ...modals.masters import User
from ...utils.utils import verify_password, create_access_token, create_refresh_token

router = APIRouter(tags=["auth"])

@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(getdb)
):
    """
    Login endpoint: returns access + refresh JWT tokens.
    """
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid username or password")

    if not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid username or password")

    access_token = create_access_token(user.id, user.username, getattr(user, "role", "user"))
    refresh_token = create_refresh_token(user.id, user.username, getattr(user, "role", "user"))

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }
