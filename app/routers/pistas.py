from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.club import Club
from app.models.pista import Pista
from app.schemas.pista import PistaCrear, PistaEditar, PistaOut

router = APIRouter(tags=["pistas"])


@router.get("/clubes/{club_id}/pistas", response_model=list[PistaOut])
def listar_pistas_de_club(club_id: int, db: Session = Depends(get_db)):
    if db.get(Club, club_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Club no encontrado")
    return db.query(Pista).filter(Pista.club_id == club_id).all()


@router.get("/pistas/{pista_id}", response_model=PistaOut)
def obtener_pista(pista_id: int, db: Session = Depends(get_db)):
    pista = db.get(Pista, pista_id)
    if pista is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pista no encontrada")
    return pista


@router.post("/clubes/{club_id}/pistas", response_model=PistaOut, status_code=status.HTTP_201_CREATED)
def crear_pista(club_id: int, datos: PistaCrear, db: Session = Depends(get_db)):
    # NOTA: en producción, proteger con Depends(requiere_admin)
    if db.get(Club, club_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Club no encontrado")

    ya_existe = (
        db.query(Pista).filter(Pista.club_id == club_id, Pista.nombre == datos.nombre).first()
    )
    if ya_existe:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe una pista con ese nombre en el club")

    pista = Pista(club_id=club_id, **datos.model_dump())
    db.add(pista)
    db.commit()
    db.refresh(pista)
    return pista


@router.put("/pistas/{pista_id}", response_model=PistaOut)
def editar_pista(pista_id: int, datos: PistaEditar, db: Session = Depends(get_db)):
    pista = db.get(Pista, pista_id)
    if pista is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pista no encontrada")

    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(pista, campo, valor)

    db.commit()
    db.refresh(pista)
    return pista


@router.delete("/pistas/{pista_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_pista(pista_id: int, db: Session = Depends(get_db)):
    pista = db.get(Pista, pista_id)
    if pista is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pista no encontrada")
    club_id = pista.club_id
    db.delete(pista)
    db.commit()
