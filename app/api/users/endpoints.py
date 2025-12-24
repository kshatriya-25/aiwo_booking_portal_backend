# backend/app/api/users/endpoints.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ...database.session import getdb
from ...modals.masters import User
from typing import List
from ...schemas.masterSchema import UserCreate, UserResponse
from ...utils.utils import get_hashed_password, response_strct, get_current_user

router = APIRouter()

@router.post("/create-superuser", tags=["bootstrap"])
def create_superuser(db: Session = Depends(getdb)):
    """
    Temporary endpoint: Creates initial admin user.
    Remove or protect it after first use!
    """

    existing_admin = db.query(User).filter(User.username == "admin").first()
    if existing_admin:
        raise HTTPException(status_code=400, detail="Admin user already exists")

    admin_user = User(
        name="Super Admin",
        username="admin",
        email="admin@tealorca.com",
        phone="9999999999",
        password_hash=get_hashed_password("123"),
        role="admin"
    )

    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)

    return response_strct(
        status_code=201,
        detail="Superuser created successfully",
        data={"username": admin_user.username, "email": admin_user.email}
    )

@router.post("/users/", response_model=UserResponse, tags=["users"])
def create_user(
    user: UserCreate,
    db: Session = Depends(getdb),
    current_user: User = Depends(get_current_user)
):

    if getattr(current_user, "role", None) != "admin":
        raise HTTPException(status_code=403, detail="Only admin can create users")

    if db.query(User).filter(User.username == user.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")

    new_user = User(
        name=user.name,
        username=user.username,
        email=user.email,
        phone=user.phone,
        password_hash=get_hashed_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user



@router.get("/users/", response_model=List[UserResponse], tags=["users"])
def get_all_users(
    db: Session = Depends(getdb),
    current_user: User = Depends(get_current_user)
):
    users = db.query(User).all()
    return users



@router.get("/users/{user_id}", response_model=UserResponse, tags=["users"])
def get_user(
    user_id: int,
    db: Session = Depends(getdb),
    current_user: User = Depends(get_current_user)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user



@router.put("/users/{user_id}", response_model=UserResponse, tags=["users"])
def update_user(
    user_id: int,
    user_update: UserCreate,
    db: Session = Depends(getdb),
    current_user: User = Depends(get_current_user)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if getattr(current_user, "role", None) != "admin" and current_user.id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this user")

    user.name = user_update.name
    user.username = user_update.username
    user.email = user_update.email
    user.phone = user_update.phone
    user.password_hash = get_hashed_password(user_update.password)

    db.commit()
    db.refresh(user)
    return user



@router.delete("/users/{user_id}", tags=["users"])
def delete_user(
    user_id: int,
    db: Session = Depends(getdb),
    current_user: User = Depends(get_current_user)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if getattr(current_user, "role", None) != "admin":
        raise HTTPException(status_code=403, detail="Only admin can delete users")

    db.delete(user)
    db.commit()
    return response_strct(
        status_code=status.HTTP_200_OK,
        detail="User deleted successfully",
        data={"deleted_user_id": user_id}
    )