"""AG-UI protocol endpoint: stream agent responses. Agent is created per-request from auth (dataset)."""
import logging
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
import httpx

from app.auth_scalekit import get_current_user
from app.config import get_settings
from app.agent import create_agent

logger = logging.getLogger(__name__)

try:
    from ag_ui.core import RunAgentInput
    from ag_ui.encoder import EventEncoder
    from agno.os.interfaces.agui.router import run_agent
except ImportError as e:
    RunAgentInput = None
    EventEncoder = None
    run_agent = None
    _agui_import_error = e
else:
    _agui_import_error = None


def _dataset_name(claims: dict) -> str:
    s = get_settings()
    sub = claims.get("sub") or "default"
    return f"{s.dataset_prefix}_{sub}".replace(".", "_").replace("-", "_")[:64]


router = APIRouter(tags=["AG-UI"])


@router.post("/agui")
async def agui_endpoint(
    run_input: RunAgentInput,
    current_user: dict = Depends(get_current_user),
):
    """AG-UI protocol: stream agent run. Agent is scoped to authenticated user's dataset."""
    if _agui_import_error:
        raise RuntimeError("ag-ui-protocol not installed") from _agui_import_error
    dataset = _dataset_name(current_user)
    agent = create_agent(dataset=dataset)
    encoder = EventEncoder()

    async def event_generator():
        async for event in run_agent(agent, run_input):
            yield encoder.encode(event)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        },
    )


@router.get("/agui/status")
async def agui_status():
    return {"status": "available"}


@router.get("/agui/models")
async def agui_models():
    """Return model ids from the LiteLLM proxy (if LITELLM_URL is set). Use one of these for LITELLM_MODEL in .env."""
    s = get_settings()
    if not s.litellm_url:
        return {"models": [], "current": s.llm_model, "hint": "Set LITELLM_URL in .env to list proxy models."}
    url = f"{s.litellm_url.rstrip('/')}/v1/models"
    headers = {}
    if s.litellm_api_key:
        headers["Authorization"] = f"Bearer {s.litellm_api_key}"
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(url, headers=headers or None)
            r.raise_for_status()
            data = r.json()
            models = [o.get("id") for o in data.get("data", []) if o.get("id")]
            return {"models": models, "current": (s.litellm_model or s.llm_model).strip() or s.llm_model, "hint": "Set LITELLM_MODEL in backend/.env to one of the model ids above, then restart."}
    except Exception as e:
        logger.warning("Could not fetch LiteLLM models: %s", e)
        return {"models": [], "current": (s.litellm_model or s.llm_model).strip() or s.llm_model, "error": str(e), "hint": "Check LITELLM_URL and LITELLM_API_KEY. Set LITELLM_MODEL to a valid model id (e.g. llama3.2 or ollama/llama3.2)."}
