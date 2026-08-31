from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.pista import TipoSuperficie


class PistaCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    tipo_superficie: TipoSuperficie = TipoSuperficie.cristal
    cubierta: bool = False
    iluminacion: bool = False
    exterior: bool = True


class PistaEditar(BaseModel):
    nombre: Optional[str] = Field(default=None, min_length=1, max_length=100)
    tipo_superficie: Optional[TipoSuperficie] = None
    cubierta: Optional[bool] = None
    iluminacion: Optional[bool] = None
    exterior: Optional[bool] = None


class PistaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    club_id: int
    nombre: str
    tipo_superficie: TipoSuperficie
    cubierta: bool
    iluminacion: bool
    exterior: bool
    puntuacion_media: Optional[Decimal] = None
    num_puntuaciones: int
