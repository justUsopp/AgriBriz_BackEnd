"""
Schémas de requête / réponse pour le service Auth.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class RegisterRequest(BaseModel):
    """Données requises pour l'inscription."""
    email: EmailStr
    phone: str
    password: str
    full_name: str
    region: str = "Dakar"


class LoginRequest(BaseModel):
    """Données requises pour la connexion."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Réponse contenant les tokens JWT."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """Profil utilisateur renvoyé au client."""
    id: str
    email: str
    phone: str
    full_name: str
    role: str
    region: str
    created_at: datetime


class UpdateProfileRequest(BaseModel):
    """Champs modifiables du profil utilisateur."""
    full_name: Optional[str] = None
    phone: Optional[str] = None
    region: Optional[str] = None
