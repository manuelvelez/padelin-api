import enum

from sqlalchemy import Column, BigInteger, String, Boolean, Integer, Numeric, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.orm import relationship

from app.db import Base


class TipoSuperficie(str, enum.Enum):
    cristal = "cristal"
    muro = "muro"
    panoramica = "panoramica"
    mixta = "mixta"


class Pista(Base):
    __tablename__ = "pista"
    __table_args__ = (UniqueConstraint("club_id", "nombre", name="uq_pista_club_nombre"),)

    id = Column(BigInteger, primary_key=True, index=True)
    club_id = Column(BigInteger, ForeignKey("club.id", ondelete="CASCADE"), nullable=False, index=True)
    nombre = Column(String(100), nullable=False)
    tipo_superficie = Column(Enum(TipoSuperficie), nullable=False, default=TipoSuperficie.cristal)
    cubierta = Column(Boolean, nullable=False, default=False)
    iluminacion = Column(Boolean, nullable=False, default=False)
    exterior = Column(Boolean, nullable=False, default=True)

    # Campo cacheado: media de puntuaciones de ESTA pista (para el desplegable en la ficha de club)
    puntuacion_media = Column(Numeric(3, 2))
    num_puntuaciones = Column(Integer, nullable=False, default=0)

    club = relationship("Club", back_populates="pistas")
    puntuaciones = relationship("PuntuacionPista", back_populates="pista", cascade="all, delete-orphan")
