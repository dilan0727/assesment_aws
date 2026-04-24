from __future__ import annotations

from functools import lru_cache
from typing import Any

from fastapi import Depends, Header, HTTPException, status

from app.config import Settings, get_settings


class CognitoVerifier:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client: Any | None = None

    def _jwk_client(self):
        if self._client is None:
            try:
                from jwt import PyJWKClient
            except Exception as exc:  # pragma: no cover
                raise RuntimeError("PyJWT[crypto] is required for Cognito auth") from exc
            issuer = self.settings.issuer
            if not issuer:
                raise RuntimeError("COGNITO_USER_POOL_ID or COGNITO_ISSUER is required")
            self._client = PyJWKClient(f"{issuer}/.well-known/jwks.json")
        return self._client

    def verify(self, token: str) -> dict[str, Any]:
        try:
            import jwt

            signing_key = self._jwk_client().get_signing_key_from_jwt(token)
            options = {"verify_aud": bool(self.settings.cognito_app_client_id)}
            audience = self.settings.cognito_app_client_id or None
            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience=audience,
                issuer=self.settings.issuer,
                options=options,
            )
            token_use = claims.get("token_use")
            if token_use not in {"id", "access"}:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unsupported Cognito token")
            return claims
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Invalid token: {exc}") from exc


@lru_cache(maxsize=1)
def get_verifier() -> CognitoVerifier:
    return CognitoVerifier(get_settings())


async def require_user(
    authorization: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
    verifier: CognitoVerifier = Depends(get_verifier),
) -> dict[str, Any]:
    if settings.cognito_auth_disabled:
        return {"sub": "local-dev", "username": "local-dev"}
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    token = authorization.split(" ", 1)[1].strip()
    return verifier.verify(token)
