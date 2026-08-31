"""
Recalcula los campos de media cacheados en `pista` y `club` cada vez
que se crea/edita/borra una PuntuacionPista o ValoracionClub.

Diseño acordado:
- pista.puntuacion_media          -> media de las puntuaciones de ESA pista.
- club.pistas_puntuacion_media    -> media GLOBAL de TODAS las puntuaciones
                                      de TODAS las pistas del club (no media
                                      de medias por pista).
- club.valoracion_club_media      -> media de ValoracionClub (independiente
                                      de las puntuaciones de pista).
"""

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.club import Club
from app.models.pista import Pista
from app.models.puntuacion_pista import PuntuacionPista
from app.models.valoracion_club import ValoracionClub


def recalcular_media_pista(db: Session, pista_id: int) -> None:
    media, num = (
        db.query(func.avg(PuntuacionPista.puntuacion_general), func.count(PuntuacionPista.id))
        .filter(PuntuacionPista.pista_id == pista_id)
        .one()
    )
    pista = db.get(Pista, pista_id)
    pista.puntuacion_media = round(media, 2) if media is not None else None
    pista.num_puntuaciones = num or 0
    db.add(pista)

    recalcular_media_pistas_del_club(db, pista.club_id)


def recalcular_media_pistas_del_club(db: Session, club_id: int) -> None:
    """Media global: todas las puntuaciones de todas las pistas del club, sin
    pasar por la media individual de cada pista (decisión tomada en la
    conversación de diseño para que sea robusta frente a pistas con pocos votos)."""
    media, num = (
        db.query(func.avg(PuntuacionPista.puntuacion_general), func.count(PuntuacionPista.id))
        .join(Pista, Pista.id == PuntuacionPista.pista_id)
        .filter(Pista.club_id == club_id)
        .one()
    )
    club = db.get(Club, club_id)
    club.pistas_puntuacion_media = round(media, 2) if media is not None else None
    club.num_puntuaciones_pistas = num or 0
    db.add(club)


def recalcular_valoracion_club(db: Session, club_id: int) -> None:
    media, num = (
        db.query(func.avg(ValoracionClub.puntuacion_general), func.count(ValoracionClub.id))
        .filter(ValoracionClub.club_id == club_id)
        .one()
    )
    club = db.get(Club, club_id)
    club.valoracion_club_media = round(media, 2) if media is not None else None
    club.num_valoraciones_club = num or 0
    db.add(club)
