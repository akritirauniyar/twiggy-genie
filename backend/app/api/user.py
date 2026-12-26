
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.user_service import (
    create_user,
    get_user,
    update_user,
    delete_user
)

router = APIRouter()


class UserCreateRequest(BaseModel):
    user_id: str
    name: str
    email: str
    phone: str


class UserUpdateRequest(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None


@router.post("/register")
def register_user(request: UserCreateRequest):
    result = create_user(
        request.user_id,
        request.name,
        request.email,
        request.phone
    )

    if not result["success"]:
        raise HTTPException(status_code=409, detail=result["message"])

    return result


@router.get("/{user_id}")
def read_user(user_id: str):
    user = get_user(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    return user


@router.put("/{user_id}")
def edit_user(user_id: str, request: UserUpdateRequest):
    result = update_user(
        user_id,
        name=request.name,
        email=request.email,
        phone=request.phone
    )

    if not result["success"]:
        raise HTTPException(status_code=404, detail=result["message"])

    return result


@router.delete("/{user_id}")
def remove_user(user_id: str):
    result = delete_user(user_id)

    if not result["success"]:
        raise HTTPException(status_code=404, detail=result["message"])

    return result
