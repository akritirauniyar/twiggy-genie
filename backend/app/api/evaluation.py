
import os
import json
import hmac
import hashlib
import base64
import time

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

SECRET_KEY = os.getenv(
    "TWIGGY_SECRET_KEY",
    "twiggy-genie-development-secret-change-before-submission"
)


def encode_base64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


class EvaluationProfile(BaseModel):
    diet: str


def create_token(diet: str):
    header = {
        "alg": "HS256",
        "typ": "JWT"
    }

    payload = {
        "sub": "evaluation_user",
        "diet": diet,
        "iat": int(time.time()),
        "exp": int(time.time()) + 3600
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
    return {
        "access_token": create_token(profile.diet),
        "token_type": "bearer",
        "expires_in": 3600,
        "diet": profile.diet
    }
