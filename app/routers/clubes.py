import math
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.club import Club
from app.schemas.club import ClubCrear, ClubEditar, ClubResumen, ClubDetalle

router = APIRouter(prefix="/clubes", tags=["clubes"])


def _bounding_box(lat: float, long: float, radio_km: float):
    """Filtrado aproximado por caja delimitadora (rápido con índice en lat/long).
    Para precisión real de distancia, migrar a PostGIS + ST_DWithin en el futuro."""
    delta_lat = radio_km / 111.0  # 1 grado de latitud ~ 111km
    delta_long = radio_km / (111.0 * math.cos(math.radians(lat)) or 1)
    return (lat - delta_lat, lat + delta_lat, long - delta_long, long + delta_long)


@router.get("", response_model=list[ClubResumen])
def listar_clubes(
    lat: Optional[float] = None,
    long: Optional[float] = Query(default=None, alias="long"),
    radio_km: float = 10.0,
    ciudad: Optional[str] = None,
    orden: str = Query(default="valoracion", pattern="^(valoracion|num_valoraciones)$"),
    pagina: int = Query(default=1, ge=1),
    tamano: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Club)

    if ciudad:
        query = query.filter(Club.ciudad.ilike(f"%{ciudad}%"))

    if lat is not None and long is not None:
        lat_min, lat_max, long_min, long_max = _bounding_box(lat, long, radio_km)
        query = query.filter(Club.latitud.between(lat_min, lat_max), Club.longitud.between(long_min, long_max))

    if orden == "valoracion":
        query = query.order_by(Club.valoracion_club_media.desc().nullslast())
    else:
        query = query.order_by(Club.num_valoraciones_club.desc())

    return query.offset((pagina - 1) * tamano).limit(tamano).all()


@router.get("/{club_id}", response_model=ClubDetalle)
def obtener_club(club_id: int, db: Session = Depends(get_db)):
    club = db.get(Club, club_id)
    if club is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Club no encontrado")
    return club


@router.post("", response_model=ClubDetalle, status_code=status.HTTP_201_CREATED)
def crear_club(datos: ClubCrear, db: Session = Depends(get_db)):
    # NOTA: en producción, proteger con Depends(requiere_admin)
    club = Club(**datos.model_dump())
    db.add(club)
    db.commit()
    db.refresh(club)
    return club


@router.put("/{club_id}", response_model=ClubDetalle)
def editar_club(club_id: int, datos: ClubEditar, db: Session = Depends(get_db)):
    club = db.get(Club, club_id)
    if club is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Club no encontrado")

    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(club, campo, valor)

    db.commit()
    db.refresh(club)
    return club


@router.delete("/{club_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_club(club_id: int, db: Session = Depends(get_db)):
    club = db.get(Club, club_id)
    if club is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Club no encontrado")
    db.delete(club)
    db.commit()
