from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.pista import PistaOut


class ClubCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    direccion: Optional[str] = None
    ciudad: Optional[str] = None
    latitud: float = Field(ge=-90, le=90)
    longitud: float = Field(ge=-180, le=180)
    telefono: Optional[str] = None
    web: Optional[str] = None


class ClubEditar(BaseModel):
    nombre: Optional[str] = Field(default=None, min_length=1, max_length=150)
    direccion: Optional[str] = None
    ciudad: Optional[str] = None
    latitud: Optional[float] = Field(default=None, ge=-90, le=90)
    longitud: Optional[float] = Field(default=None, ge=-180, le=180)
    telefono: Optional[str] = None
    web: Optional[str] = None


class ClubResumen(BaseModel):
    """Para listados (GET /clubes) - sin el detalle de pistas."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    ciudad: Optional[str]
    latitud: float
    longitud: float
    valoracion_club_media: Optional[Decimal] = None
    num_valoraciones_club: int
    pistas_puntuacion_media: Optional[Decimal] = None
    num_puntuaciones_pistas: int


class ClubDetalle(ClubResumen):
    """Para GET /clubes/{id} - incluye desglose de pistas."""
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    web: Optional[str] = None
    pistas: List[PistaOut] = []
