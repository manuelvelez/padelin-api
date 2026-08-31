from sqlalchemy import Column, BigInteger, String, Float, Integer, Numeric, DateTime, func
from sqlalchemy.orm import relationship

from app.db import Base


class Club(Base):
    __tablename__ = "club"

    id = Column(BigInteger, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False)
    direccion = Column(String(255))
    ciudad = Column(String(100), index=True)
    latitud = Column(Float, nullable=False)
    longitud = Column(Float, nullable=False)
    telefono = Column(String(30))
    web = Column(String(255))
    fecha_alta = Column(DateTime(timezone=True), server_default=func.now())

    # Campos cacheados (recalculados por rating_service tras cada INSERT/UPDATE)
    valoracion_club_media = Column(Numeric(3, 2))
    num_valoraciones_club = Column(Integer, nullable=False, default=0)
    pistas_puntuacion_media = Column(Numeric(3, 2))
    num_puntuaciones_pistas = Column(Integer, nullable=False, default=0)

    pistas = relationship("Pista", back_populates="club", cascade="all, delete-orphan")
    valoraciones = relationship("ValoracionClub", back_populates="club", cascade="all, delete-orphan")
