from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PuntuacionPistaIn(BaseModel):
    puntuacion_general: int = Field(ge=1, le=5)
    puntuacion_suelo: Optional[int] = Field(default=None, ge=1, le=5)
    puntuacion_cristales: Optional[int] = Field(default=None, ge=1, le=5)
    puntuacion_iluminacion: Optional[int] = Field(default=None, ge=1, le=5)
    comentario: Optional[str] = Field(default=None, max_length=2000)


class PuntuacionPistaOut(PuntuacionPistaIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    pista_id: int
    fecha_creacion: datetime
    fecha_actualizacion: datetime


class ValoracionClubIn(BaseModel):
    puntuacion_general: int = Field(ge=1, le=5)
    puntuacion_vestuarios: Optional[int] = Field(default=None, ge=1, le=5)
    puntuacion_parking: Optional[int] = Field(default=None, ge=1, le=5)
    puntuacion_atencion: Optional[int] = Field(default=None, ge=1, le=5)
    puntuacion_relacion_calidad_precio: Optional[int] = Field(default=None, ge=1, le=5)
    comentario: Optional[str] = Field(default=None, max_length=2000)


class ValoracionClubOut(ValoracionClubIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    club_id: int
    fecha_creacion: datetime
    fecha_actualizacion: datetime
