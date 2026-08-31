from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.club import Club
from app.models.usuario import Usuario
from app.models.valoracion_club import ValoracionClub
from app.schemas.rating import ValoracionClubIn, ValoracionClubOut
from app.security import obtener_usuario_actual
from app.services.rating_service import recalcular_valoracion_club

router = APIRouter(prefix="/clubes/{club_id}/valoraciones", tags=["valoraciones"])


def _obtener_club_o_404(db: Session, club_id: int) -> Club:
    club = db.get(Club, club_id)
    if club is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Club no encontrado")
    return club


@router.get("", response_model=list[ValoracionClubOut])
def listar_valoraciones(
    club_id: int,
    pagina: int = Query(default=1, ge=1),
    tamano: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    _obtener_club_o_404(db, club_id)
    return (
        db.query(ValoracionClub)
        .filter(ValoracionClub.club_id == club_id)
        .order_by(ValoracionClub.fecha_creacion.desc())
        .offset((pagina - 1) * tamano)
        .limit(tamano)
        .all()
    )


@router.get("/mia", response_model=ValoracionClubOut)
def mi_valoracion(
    club_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    _obtener_club_o_404(db, club_id)
    valoracion = (
        db.query(ValoracionClub)
        .filter(ValoracionClub.club_id == club_id, ValoracionClub.usuario_id == usuario.id)
        .first()
    )
    if valoracion is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todavía no has valorado este club")
    return valoracion


@router.post("", response_model=ValoracionClubOut)
def crear_o_actualizar_valoracion(
    club_id: int,
    datos: ValoracionClubIn,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    """Upsert: mismo patrón que las puntuaciones de pista (restricción
    UNIQUE (usuario_id, club_id) en la BD)."""
    _obtener_club_o_404(db, club_id)

    valoracion = (
        db.query(ValoracionClub)
        .filter(ValoracionClub.club_id == club_id, ValoracionClub.usuario_id == usuario.id)
        .first()
    )

    if valoracion is None:
        valoracion = ValoracionClub(club_id=club_id, usuario_id=usuario.id, **datos.model_dump())
        db.add(valoracion)
    else:
        for campo, valor in datos.model_dump().items():
            setattr(valoracion, campo, valor)

    db.flush()
    recalcular_valoracion_club(db, club_id)
    db.commit()
    db.refresh(valoracion)
    return valoracion


@router.delete("/mia", status_code=status.HTTP_204_NO_CONTENT)
def borrar_mi_valoracion(
    club_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    valoracion = (
        db.query(ValoracionClub)
        .filter(ValoracionClub.club_id == club_id, ValoracionClub.usuario_id == usuario.id)
        .first()
    )
    if valoracion is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No tienes una valoración para este club")

    db.delete(valoracion)
    db.flush()
    recalcular_valoracion_club(db, club_id)
    db.commit()
