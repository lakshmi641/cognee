"""Scalekit JWT verification using JWKS (PyJWT + PyJWKClient)."""
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

HTTPBearerScheme = HTTPBearer(auto_error=False)


def verify_scalekit_token(
    token: str,
    jwks_url: str,
    audience: str | None = None,
    issuer: str | None = None,
) -> dict:
    """Verify JWT with Scalekit JWKS; return decoded claims."""
    if not jwks_url or not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing JWKS URL or token",
        )
    try:
        jwks_client = PyJWKClient(jwks_url)
        signing_key = jwks_client.get_signing_key_from_jwt(token)
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=audience or None,
            issuer=issuer or None,
            options={"verify_aud": bool(audience), "verify_iss": bool(issuer)},
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired",
        )
    except jwt.JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {e!s}",
        )


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearerScheme)],
) -> dict:
    """FastAPI dependency: require Bearer token and return Scalekit claims (e.g. sub, email)."""
    from app.config import get_settings

    settings = get_settings()
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header",
        )
    token = credentials.credentials
    return verify_scalekit_token(
        token,
        jwks_url=settings.scalekit_jwks_url,
        audience=settings.scalekit_audience or None,
        issuer=settings.scalekit_issuer or None,
    )


def optional_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearerScheme)],
) -> dict | None:
    """Optional auth: if token present, return claims; else None."""
    from app.config import get_settings

    settings = get_settings()
    if not credentials or not settings.scalekit_jwks_url:
        return None
    try:
        return verify_scalekit_token(
            credentials.credentials,
            jwks_url=settings.scalekit_jwks_url,
            audience=settings.scalekit_audience or None,
            issuer=settings.scalekit_issuer or None,
        )
    except HTTPException:
        return None
