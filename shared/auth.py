"""
Utilitaires d'authentification JWT partagés.
- Création de tokens (access + refresh)
- Dépendance FastAPI pour protéger les routes
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# ---------------------------------------------------------------------------
# Configuration par défaut (surchargée par chaque service via son config.py)
# ---------------------------------------------------------------------------
JWT_SECRET = "change-me-in-production"
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

security_scheme = HTTPBearer()


# ---------------------------------------------------------------------------
# Création de tokens
# ---------------------------------------------------------------------------

def create_access_token(
    data: dict[str, Any],
    secret: str = JWT_SECRET,
    expires_delta: timedelta | None = None,
) -> str:
    """Générer un access token JWT."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, secret, algorithm=JWT_ALGORITHM)


def create_refresh_token(
    data: dict[str, Any],
    secret: str = JWT_SECRET,
    expires_delta: timedelta | None = None,
) -> str:
    """Générer un refresh token JWT."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    )
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, secret, algorithm=JWT_ALGORITHM)


# ---------------------------------------------------------------------------
# Décodage / vérification
# ---------------------------------------------------------------------------

def decode_token(token: str, secret: str = JWT_SECRET) -> dict[str, Any]:
    """Décoder et vérifier un token JWT. Lève HTTPException si invalide."""
    try:
        payload = jwt.decode(token, secret, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expiré",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide",
        )


# ---------------------------------------------------------------------------
# Dépendance FastAPI — injecter l'utilisateur courant
# ---------------------------------------------------------------------------

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
) -> dict[str, Any]:
    """
    Dépendance FastAPI.
    Extrait et vérifie le JWT Bearer, retourne le payload (user_id, role…).
    """
    payload = decode_token(credentials.credentials)
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Type de token invalide",
        )
    return payload
