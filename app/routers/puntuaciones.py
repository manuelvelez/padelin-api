from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.pista import Pista
from app.models.puntuacion_pista import PuntuacionPista
from app.models.usuario import Usuario
from app.schemas.rating import PuntuacionPistaIn, PuntuacionPistaOut
from app.security import obtener_usuario_actual
from app.services.rating_service import recalcular_media_pista

router = APIRouter(prefix="/pistas/{pista_id}/puntuaciones", tags=["puntuaciones"])


def _obtener_pista_o_404(db: Session, pista_id: int) -> Pista:
    pista = db.get(Pista, pista_id)
    if pista is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pista no encontrada")
    return pista


@router.get("", response_model=list[PuntuacionPistaOut])
def listar_puntuaciones(
    pista_id: int,
    pagina: int = Query(default=1, ge=1),
    tamano: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    _obtener_pista_o_404(db, pista_id)
    return (
        db.query(PuntuacionPista)
        .filter(PuntuacionPista.pista_id == pista_id)
        .order_by(PuntuacionPista.fecha_creacion.desc())
        .offset((pagina - 1) * tamano)
        .limit(tamano)
        .all()
    )


@router.get("/mia", response_model=PuntuacionPistaOut)
def mi_puntuacion(
    pista_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    _obtener_pista_o_404(db, pista_id)
    puntuacion = (
        db.query(PuntuacionPista)
        .filter(PuntuacionPista.pista_id == pista_id, PuntuacionPista.usuario_id == usuario.id)
        .first()
    )
    if puntuacion is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todavía no has puntuado esta pista")
    return puntuacion


@router.post("", response_model=PuntuacionPistaOut)
def crear_o_actualizar_puntuacion(
    pista_id: int,
    datos: PuntuacionPistaIn,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    """Upsert: si el usuario ya puntuó esta pista, actualiza en vez de duplicar
    (restricción UNIQUE (usuario_id, pista_id) en la BD)."""
    _obtener_pista_o_404(db, pista_id)

    puntuacion = (
        db.query(PuntuacionPista)
        .filter(PuntuacionPista.pista_id == pista_id, PuntuacionPista.usuario_id == usuario.id)
        .first()
    )

    if puntuacion is None:
        puntuacion = PuntuacionPista(pista_id=pista_id, usuario_id=usuario.id, **datos.model_dump())
        db.add(puntuacion)
    else:
        for campo, valor in datos.model_dump().items():
            setattr(puntuacion, campo, valor)

    db.flush()  # asegura que la fila está escrita antes de recalcular medias
    recalcular_media_pista(db, pista_id)
    db.commit()
    db.refresh(puntuacion)
    return puntuacion


@router.delete("/mia", status_code=status.HTTP_204_NO_CONTENT)
def borrar_mi_puntuacion(
    pista_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    puntuacion = (
        db.query(PuntuacionPista)
        .filter(PuntuacionPista.pista_id == pista_id, PuntuacionPista.usuario_id == usuario.id)
        .first()
    )
    if puntuacion is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No tienes una puntuación para esta pista")

    db.delete(puntuacion)
    db.flush()
    recalcular_media_pista(db, pista_id)
    db.commit()
