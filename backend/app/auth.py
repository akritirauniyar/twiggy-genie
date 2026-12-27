import os
import json
import hmac
import hashlib
import base64
import time


SECRET_KEY = os.getenv(
    "TWIGGY_SECRET_KEY",
    "twiggy-genie-development-secret-change-before-submission"
)


def verify_eval_token(token: str):
    try:
        parts = token.split(".")

        if len(parts) != 3:
            return None

        header_part, payload_part, signature_part = parts

        header_padding = "=" * (-len(header_part) % 4)
        header = json.loads(
            base64.urlsafe_b64decode(header_part + header_padding)
        )

        if header.get("alg") != "HS256":
            return None

        message = f"{header_part}.{payload_part}"

        expected_signature = hmac.new(
            SECRET_KEY.encode(),
            message.encode(),
            hashlib.sha256
        ).digest()

        signature_padding = "=" * (-len(signature_part) % 4)
        supplied_signature = base64.urlsafe_b64decode(
            signature_part + signature_padding
        )

        if not hmac.compare_digest(
            expected_signature,
            supplied_signature
        ):
            return None

        payload_padding = "=" * (-len(payload_part) % 4)
        payload = json.loads(
            base64.urlsafe_b64decode(payload_part + payload_padding)
        )

        if payload.get("exp", 0) <= time.time():
            return None

        if not payload.get("sub"):
            return None

        return payload

    except Exception:
        return None
