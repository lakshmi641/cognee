"""Process user dataset: build knowledge graph (Neo4j) and vectors."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth_scalekit import get_current_user
from app.config import get_settings

router = APIRouter(prefix="/api", tags=["cognify"])


def _dataset_name(claims: dict) -> str:
    s = get_settings()
    sub = claims.get("sub") or "default"
    return f"{s.dataset_prefix}_{sub}".replace(".", "_").replace("-", "_")[:64]


class CognifyBody(BaseModel):
    datasets: list[str] | None = None


@router.post("/cognify")
async def cognify(
    current_user: dict = Depends(get_current_user),
    body: CognifyBody = None,
):
    """Run cognify on the authenticated user's dataset (or specified list)."""
    import cognee
    dataset = _dataset_name(current_user)
    datasets = (body and body.datasets) or [dataset]
    await cognee.cognify(datasets=datasets)
    return {"ok": True, "datasets": datasets}
