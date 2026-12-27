
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

from app.agent import process_request
from app.auth import verify_eval_token
from app.services.user_service import get_user


router = APIRouter()

user_conversations = {}


class AgentRequest(BaseModel):
    message: str


@router.post("/chat")
async def chat_with_agent(
    request: AgentRequest,
    authorization: str = Header(default=None)
):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Bearer token required."
        )

    token = authorization.split(" ", 1)[1]

    payload = verify_eval_token(token)

    if not payload:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token."
        )

    user_id = payload["sub"]

    if not get_user(user_id):
        raise HTTPException(
            status_code=401,
            detail="User not found."
        )

    profile = {
        "diet": payload.get("diet"),
        "allergens": payload.get("allergens", []),
        "city": payload.get("city"),
        "budget": payload.get("budget", 500)
    }

    conversation = user_conversations.setdefault(user_id, {})

    return await process_request(
        message=request.message,
        profile=profile,
        conversation=conversation,
        authorization=authorization
    )
