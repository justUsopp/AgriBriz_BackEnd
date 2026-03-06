"""
Routes HTTP du microservice Contact.
"""

from fastapi import APIRouter, Depends

from shared.auth import get_current_user
from shared.database import Database
from shared.models import APIResponse

from .config import settings
from .schemas import (
    ContactCreateRequest,
    ContactResponse,
    ContactUpdateRequest,
)
from .service import ContactService

router = APIRouter(prefix="", tags=["Contact"])


# ---------------------------------------------------------------------------
# Dépendances
# ---------------------------------------------------------------------------

def get_db():
    """Retourner le handle de la base contact."""
    return Database.get_db(settings.DB_NAME)


def get_contact_service(db=Depends(get_db)) -> ContactService:
    """Instancier le service Contact avec la base injectée."""
    return ContactService(db)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/", response_model=APIResponse)
async def list_contacts(
    current_user: dict = Depends(get_current_user),
    svc: ContactService = Depends(get_contact_service),
):
    """Retourner tous les contacts de l'utilisateur."""
    contacts = await svc.list_contacts(current_user["sub"])
    data = [
        ContactResponse(
            id=str(c["_id"]),
            name=c["name"],
            phone=c["phone"],
            type=c["type"],
            region=c["region"],
            products=c.get("products", []),
            notes=c.get("notes", ""),
        ).model_dump()
        for c in contacts
    ]
    return APIResponse(data=data)


@router.post("/", response_model=APIResponse)
async def create_contact(
    data: ContactCreateRequest,
    current_user: dict = Depends(get_current_user),
    svc: ContactService = Depends(get_contact_service),
):
    """Créer un nouveau contact."""
    contact = await svc.create_contact(current_user["sub"], data)
    return APIResponse(
        data={"id": str(contact["_id"])},
        message="Contact créé",
    )


@router.put("/{contact_id}", response_model=APIResponse)
async def update_contact(
    contact_id: str,
    data: ContactUpdateRequest,
    current_user: dict = Depends(get_current_user),
    svc: ContactService = Depends(get_contact_service),
):
    """Mettre à jour un contact existant."""
    contact = await svc.update_contact(current_user["sub"], contact_id, data)
    return APIResponse(
        data={"id": str(contact["_id"])},
        message="Contact mis à jour",
    )


@router.delete("/{contact_id}", response_model=APIResponse)
async def delete_contact(
    contact_id: str,
    current_user: dict = Depends(get_current_user),
    svc: ContactService = Depends(get_contact_service),
):
    """Supprimer un contact."""
    await svc.delete_contact(current_user["sub"], contact_id)
    return APIResponse(message="Contact supprimé")
