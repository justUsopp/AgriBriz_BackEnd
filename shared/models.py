"""
Modèles Pydantic partagés entre les microservices.
"""

from datetime import datetime, timezone
from typing import Annotated, Any

from bson import ObjectId
from pydantic import BaseModel, Field, GetJsonSchemaHandler
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import core_schema


# ---------------------------------------------------------------------------
# Support ObjectId ↔ Pydantic v2
# ---------------------------------------------------------------------------

class PyObjectId(str):
    """Type personnalisé pour sérialiser/désérialiser les ObjectId MongoDB."""

    @classmethod
    def __get_pydantic_core_schema__(cls, _source_type: Any, _handler: Any) -> core_schema.CoreSchema:
        return core_schema.no_info_plain_validator_function(cls.validate)

    @classmethod
    def validate(cls, v: Any) -> str:
        if isinstance(v, ObjectId):
            return str(v)
        if isinstance(v, str) and ObjectId.is_valid(v):
            return v
        raise ValueError(f"Invalid ObjectId: {v}")

    @classmethod
    def __get_pydantic_json_schema__(
        cls, _schema: core_schema.CoreSchema, handler: GetJsonSchemaHandler
    ) -> JsonSchemaValue:
        return {"type": "string"}


# ---------------------------------------------------------------------------
# Modèle de base avec id + timestamps
# ---------------------------------------------------------------------------

class TimestampMixin(BaseModel):
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class MongoBaseModel(TimestampMixin):
    id: Annotated[PyObjectId, Field(alias="_id", default=None)]

    model_config = {"populate_by_name": True, "arbitrary_types_allowed": True}


# ---------------------------------------------------------------------------
# Enveloppe standard de réponse API
# ---------------------------------------------------------------------------

class APIResponse(BaseModel):
    status: str = "success"
    data: Any = None
    message: str = ""


class APIErrorResponse(BaseModel):
    status: str = "error"
    detail: str
    code: int
