"""
Routes HTTP du microservice Auth.
"""

from fastapi import APIRouter, Depends

from shared.auth import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
)
from shared.database import Database

from .config import settings
from .schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UpdateProfileRequest,
    UserResponse,
)
from .service import AuthService

router = APIRouter(prefix="", tags=["Auth"])


# ---------------------------------------------------------------------------
# Dépendances
# ---------------------------------------------------------------------------

def get_db():
    """Retourner le handle de la base auth."""
    return Database.get_db(settings.DB_NAME)


def get_auth_service(db=Depends(get_db)) -> AuthService:
    """Instancier le service Auth avec la base injectée."""
    return AuthService(db)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("/register", response_model=TokenResponse)
async def register(data: RegisterRequest, svc: AuthService = Depends(get_auth_service)):
    """Inscription d'un nouvel utilisateur."""
    user = await svc.register(data)
    payload = {"sub": user["_id"], "role": user["role"]}
    return TokenResponse(
        access_token=create_access_token(payload, secret=settings.JWT_SECRET),
        refresh_token=create_refresh_token(payload, secret=settings.JWT_SECRET),
    )


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, svc: AuthService = Depends(get_auth_service)):
    """Connexion d'un utilisateur existant."""
    user = await svc.authenticate(data.email, data.password)
    payload = {"sub": user["_id"], "role": user["role"]}
    return TokenResponse(
        access_token=create_access_token(payload, secret=settings.JWT_SECRET),
        refresh_token=create_refresh_token(payload, secret=settings.JWT_SECRET),
    )


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: dict = Depends(get_current_user),
    svc: AuthService = Depends(get_auth_service),
):
    """Récupérer le profil de l'utilisateur connecté."""
    user = await svc.get_user_by_id(current_user["sub"])
    return UserResponse(
        id=user["_id"],
        email=user["email"],
        phone=user["phone"],
        full_name=user["full_name"],
        role=user["role"],
        region=user["region"],
        created_at=user["created_at"],
    )


@router.put("/me", response_model=UserResponse)
async def update_me(
    data: UpdateProfileRequest,
    current_user: dict = Depends(get_current_user),
    svc: AuthService = Depends(get_auth_service),
):
    """Mettre à jour le profil de l'utilisateur connecté."""
    user = await svc.update_profile(current_user["sub"], data)
    return UserResponse(
        id=user["_id"],
        email=user["email"],
        phone=user["phone"],
        full_name=user["full_name"],
        role=user["role"],
        region=user["region"],
        created_at=user["created_at"],
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    current_user: dict = Depends(get_current_user),
    svc: AuthService = Depends(get_auth_service),
):
    """Rafraîchir les tokens à partir du refresh token."""
    # Décoder vérifie déjà la validité ; on génère de nouveaux tokens
    user = await svc.get_user_by_id(current_user["sub"])
    payload = {"sub": user["_id"], "role": user["role"]}
    return TokenResponse(
        access_token=create_access_token(payload, secret=settings.JWT_SECRET),
        refresh_token=create_refresh_token(payload, secret=settings.JWT_SECRET),
    )
