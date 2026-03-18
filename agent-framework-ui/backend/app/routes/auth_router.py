"""Backend OAuth login/callback so state lives on the server (avoids 'No matching state' in browser)."""
import base64
import hashlib
import secrets
from urllib.parse import quote, urlencode

from fastapi import APIRouter
from fastapi.responses import RedirectResponse
import httpx

from app.config import get_settings

router = APIRouter(prefix="/auth", tags=["auth"])

# In-memory store: state -> { "code_verifier": str, "return_to": str }
_state_store: dict[str, dict] = {}

# Frontend base URL (port must match where Next.js runs)
FRONTEND_BASE = "http://localhost:3002"
BACKEND_CALLBACK_URI = "http://localhost:8000/auth/callback"


def _scalekit_base_url() -> str:
    jwks = get_settings().scalekit_jwks_url or ""
    if jwks.endswith("/keys"):
        return jwks[:-5].rstrip("/")
    if "/keys" in jwks:
        return jwks.split("/keys")[0].rstrip("/")
    return ""


def _pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("utf-8")).digest()
    b64 = base64.urlsafe_b64encode(digest).decode("utf-8").rstrip("=")
    return b64


@router.get("/login")
async def auth_login(returnTo: str = "/app"):
    """Start OAuth: store state+PKCE on server, redirect to Scalekit."""
    settings = get_settings()
    base = _scalekit_base_url()
    client_id = getattr(settings, "scalekit_client_id", "") or ""
    if not base or not settings.scalekit_jwks_url or not client_id:
        return RedirectResponse(
            url=f"{FRONTEND_BASE}/?error=auth_failed&msg=Backend+auth+not+configured",
            status_code=302,
        )

    state = secrets.token_urlsafe(24)
    code_verifier = secrets.token_urlsafe(32)
    code_challenge = _pkce_challenge(code_verifier)

    _state_store[state] = {"code_verifier": code_verifier, "return_to": returnTo or "/app"}

    params = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": BACKEND_CALLBACK_URI,
        "scope": "openid email profile",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }
    org_id = getattr(settings, "scalekit_organization_id", "") or ""
    if org_id:
        params["organization_id"] = org_id

    auth_url = f"{base}/oauth/authorize?{urlencode(params)}"
    return RedirectResponse(url=auth_url, status_code=302)


@router.get("/callback")
async def auth_callback(code: str = "", state: str = "", error: str = ""):
    """Scalekit redirects here. Exchange code for tokens, redirect to frontend with token."""
    if error:
        return RedirectResponse(
            url=f"{FRONTEND_BASE}/?error=auth_failed&msg={quote(error)}",
            status_code=302,
        )
    if not code or not state:
        return RedirectResponse(
            url=f"{FRONTEND_BASE}/?error=auth_failed&msg=Missing+code+or+state",
            status_code=302,
        )
    stored = _state_store.pop(state, None)
    if not stored:
        return RedirectResponse(
            url=f"{FRONTEND_BASE}/?error=auth_failed&msg=Invalid+or+expired+state",
            status_code=302,
        )
    code_verifier = stored["code_verifier"]
    return_to = stored.get("return_to", "/app")

    settings = get_settings()
    base = _scalekit_base_url()
    client_id = getattr(settings, "scalekit_client_id", "")

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{base}/oauth/token",
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": BACKEND_CALLBACK_URI,
                "client_id": client_id,
                "code_verifier": code_verifier,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
    if resp.status_code != 200:
        msg = (resp.text or f"Token exchange failed {resp.status_code}")[:200]
        return RedirectResponse(
            url=f"{FRONTEND_BASE}/?error=auth_failed&msg={quote(msg)}",
            status_code=302,
        )
    data = resp.json()
    access_token = data.get("access_token")
    if not access_token:
        return RedirectResponse(
            url=f"{FRONTEND_BASE}/?error=auth_failed&msg=No+access_token+in+response",
            status_code=302,
        )
    # Redirect to frontend with token (query param; fragment is not sent in 302)
    return RedirectResponse(
        url=f"{FRONTEND_BASE}/callback?access_token={quote(access_token)}&returnTo={quote(return_to)}",
        status_code=302,
    )
