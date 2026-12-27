
import os
import json
import hmac
import hashlib
import base64
import time
import uuid

from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.user_service import create_user

router = APIRouter()

SECRET_KEY = os.getenv(
    "TWIGGY_SECRET_KEY",
    "twiggy-genie-development-secret-change-before-submission"
)


def encode_base64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


class EvaluationProfile(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str = Field(min_length=1)
    budget: float = Field(default=500, gt=0)


def create_token(user_id: str, profile: EvaluationProfile):
    header = {
        "alg": "HS256",
        "typ": "JWT"
    }

    issued_at = int(time.time())

    payload = {
        "sub": user_id,
        "diet": profile.diet,
        "allergens": profile.allergens,
        "city": profile.city,
        "budget": profile.budget,
        "iat": issued_at,
        "exp": issued_at + 3600
    }

    header_encoded = encode_base64(
        json.dumps(header, separators=(",", ":")).encode()
    )

    payload_encoded = encode_base64(
        json.dumps(payload, separators=(",", ":")).encode()
    )

    message = f"{header_encoded}.{payload_encoded}"

    signature = hmac.new(
        SECRET_KEY.encode(),
        message.encode(),
        hashlib.sha256
    ).digest()

    return f"{message}.{encode_base64(signature)}"


@router.post("/token")
def generate_token(profile: EvaluationProfile):
    user_id = f"eval_{uuid.uuid4().hex}"

    result = create_user(
        user_id=user_id,
        name="Evaluation User",
        email=f"{user_id}@twiggy.local",
        phone="0000000000"
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail="Could not create evaluation user."
        )

    return {
        "token": create_token(user_id, profile)
    }
