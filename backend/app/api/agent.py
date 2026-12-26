
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any

from app.agent import process_request

router = APIRouter()


class AgentRequest(BaseModel):
    message: str
    profile: Optional[Dict[str, Any]] = None


@router.post("/chat")
def chat_with_agent(request: AgentRequest):
    return process_request(
        message=request.message,
        profile=request.profile
    )
