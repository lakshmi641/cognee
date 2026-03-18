"""Hybrid search over user's Cognee knowledge graph."""
from fastapi import APIRouter, Depends
from typing import Annotated
from pydantic import BaseModel

from app.auth_scalekit import get_current_user
from app.config import get_settings

router = APIRouter(prefix="/api", tags=["search"])


def _dataset_name(claims: dict) -> str:
    s = get_settings()
    sub = claims.get("sub") or "default"
    return f"{s.dataset_prefix}_{sub}".replace(".", "_").replace("-", "_")[:64]


class SearchBody(BaseModel):
    query: str
    only_context: bool = False
    verbose: bool = False


@router.post("/search")
async def search(
    current_user: Annotated[dict, Depends(get_current_user)],
    body: SearchBody,
):
    """Search the user's knowledge graph; returns answer and optional context."""
    import cognee
    from cognee.api.v1.search import SearchType
    dataset = _dataset_name(current_user)
    if not body:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Request body required")
    results = await cognee.search(
        body.query,
        datasets=dataset,
        query_type=SearchType.GRAPH_COMPLETION,
        only_context=body.only_context,
        verbose=body.verbose,
    )
    # Serialize for JSON
    out = []
    for r in results:
        item = {"dataset_id": str(r.dataset_id) if r.dataset_id else None, "dataset_name": r.dataset_name}
        if hasattr(r, "search_result") and r.search_result is not None:
            item["search_result"] = r.search_result
        if hasattr(r, "text_result") and r.text_result is not None:
            item["text_result"] = r.text_result
        if hasattr(r, "context_result") and r.context_result is not None:
            item["context_result"] = r.context_result
        out.append(item)
    return {"results": out}
