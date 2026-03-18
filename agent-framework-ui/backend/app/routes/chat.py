"""Chat endpoint: Agno agent with search_knowledge tool (Cognee)."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth_scalekit import get_current_user
from app.config import get_settings
from app.agent import create_agent

router = APIRouter(prefix="/api", tags=["chat"])


def _dataset_name(claims: dict) -> str:
    s = get_settings()
    sub = claims.get("sub") or "default"
    return f"{s.dataset_prefix}_{sub}".replace(".", "_").replace("-", "_")[:64]


class ChatBody(BaseModel):
    message: str


@router.post("/chat")
async def chat(
    current_user: dict = Depends(get_current_user),
    body: ChatBody = None,
):
    """Send a message to the agent; agent uses search over user's knowledge."""
    if not body or not (body.message or "").strip():
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="message required")
    dataset = _dataset_name(current_user)
    agent = create_agent(dataset=dataset)
    # Run agent synchronously for simple request/response (no streaming here)
    response = await agent.arun(body.message.strip())
    return {"response": str(response.content) if response and response.content else ""}
