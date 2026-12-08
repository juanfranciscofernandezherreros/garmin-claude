"""Forma única de error de la API (spec 0089, T006 y decisiones §5)."""
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ApiError(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    message: str
    request_id: Optional[str] = None
    field_errors: Optional[dict] = None
