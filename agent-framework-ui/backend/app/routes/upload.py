"""Upload documents or text into user-scoped Cognee dataset."""
import os
import tempfile
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.auth_scalekit import get_current_user
from app.config import get_settings

router = APIRouter(prefix="/api", tags=["upload"])


def _chunk_text(text: str, max_chars: int = 8000) -> list[str]:
    """Split long text into chunks within embedding context limits."""
    text = text.strip()
    if len(text) <= max_chars:
        return [text] if text else []
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    # Prefer splitting on paragraph boundaries
    for para in text.split("\n\n"):
        para = para.strip()
        if not para:
            continue
        # If a single paragraph is huge, hard-split it
        if len(para) > max_chars:
            while len(para) > max_chars:
                chunks.append(para[:max_chars])
                para = para[max_chars:]
            if para:
                chunks.append(para)
            continue
        if current_len + len(para) + 2 > max_chars and current:
            chunks.append("\n\n".join(current))
            current = [para]
            current_len = len(para)
        else:
            current.append(para)
            current_len += len(para) + 2
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def _dataset_name(claims: dict) -> str:
    s = get_settings()
    sub = claims.get("sub") or "default"
    return f"{s.dataset_prefix}_{sub}".replace(".", "_").replace("-", "_")[:64]


@router.post("/upload")
async def upload(
    current_user: dict = Depends(get_current_user),
    file: UploadFile = File(None),
    text: str = Form(None),
):
    """Ingest a file or raw text into the authenticated user's dataset."""
    dataset = _dataset_name(current_user)
    if file and file.filename:
        contents = await file.read()
        if file.content_type and "text" in (file.content_type or ""):
            full_text = contents.decode("utf-8", errors="replace")
            chunks = _chunk_text(full_text)
            if not chunks:
                raise HTTPException(status_code=400, detail="Uploaded text file is empty.")
            try:
                import cognee
                for chunk in chunks:
                    await cognee.add(chunk, dataset_name=dataset)
            except ValueError as e:
                # Surface embedding context errors more clearly to the client
                raise HTTPException(status_code=400, detail=str(e)) from e
            return {"ok": True, "dataset": dataset}
        else:
            suffix = os.path.splitext(file.filename or "")[1] or ".bin"
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            tmp.write(contents)
            tmp.flush()
            data = tmp.name
            tmp.close()
        try:
            import cognee
            await cognee.add(data, dataset_name=dataset)
        finally:
            if isinstance(data, str) and os.path.isfile(data):
                try:
                    os.unlink(data)
                except OSError:
                    pass
    elif text and text.strip():
        import cognee
        chunks = _chunk_text(text)
        if not chunks:
            raise HTTPException(status_code=400, detail="Text is empty after trimming.")
        for chunk in chunks:
            await cognee.add(chunk, dataset_name=dataset)
    else:
        raise HTTPException(status_code=400, detail="Provide either 'file' or 'text'.")
    return {"ok": True, "dataset": dataset}


@router.post("/add")
async def add_text(
    current_user: dict = Depends(get_current_user),
    text: str = Form(...),
):
    """Add raw text to the user's dataset."""
    dataset = _dataset_name(current_user)
    import cognee
    await cognee.add(text.strip(), dataset_name=dataset)
    return {"ok": True, "dataset": dataset}
