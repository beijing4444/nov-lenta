from datetime import timedelta
from typing import List, Optional

import bcrypt
from aiohttp.abc import HTTPException
from fastapi import APIRouter, Query
from fastapi.params import Depends
from jose import jwt
from starlette import status

from users.managers import user_manager
from users.models import AdminUser, RegularUser, PERMISSIONS
from users.services import UserService, ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_MINUTES

users_router = APIRouter(prefix="/users", tags=["users"])

@users_router.post("")
def add_user(username: str, password: str, email: str, is_admin: bool, permissions: Optional[List[str]] = Query(
    default=None,
    title="Permissions",
    examples=PERMISSIONS,
    enum = PERMISSIONS
)):
    hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    if is_admin:
        user = AdminUser(username=username, password=hashed_password,email=email)
    else:
        user = RegularUser(username=username,password=hashed_password, email=email, permissions=permissions)

    user_manager.add_user(user)
    return {"message": f"User {username} was added"}

@users_router.get("/{username}")
def get_all_user():
    return user_manager.get_all_user()

@users_router.get("/login")
def login(username: str, password: str):
    user = UserService.authenticate_user(username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORISED,
            detail="Inocorrect username or password"

        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expires = timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)

    access_token = UserService.create_token(data={"sub": username}, expires_delta=access_token_expires)
    refresh_token = UserService.create_token(data={"sub": username}, expires_delta=refresh_token_expires)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
    }

@users_router.get("/me")
def me(current_user = Depends(UserService.get_current_user)):
    return {"message": f"Hello {current_user.username}"}
