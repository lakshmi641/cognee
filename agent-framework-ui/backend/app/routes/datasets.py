"""List user's datasets (Cognee)."""
from fastapi import APIRouter, Depends

from app.auth_scalekit import get_current_user
from app.config import get_settings

router = APIRouter(prefix="/api", tags=["datasets"])


def _dataset_name(claims: dict) -> str:
    s = get_settings()
    sub = claims.get("sub") or "default"
    return f"{s.dataset_prefix}_{sub}".replace(".", "_").replace("-", "_")[:64]


@router.get("/datasets")
async def list_datasets(current_user: dict = Depends(get_current_user)):
    """Return the current user's dataset name (single dataset per user in this app)."""
    name = _dataset_name(current_user)
    return {"datasets": [{"name": name}]}
