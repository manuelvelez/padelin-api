from sqlalchemy import (
    Column, BigInteger, SmallInteger, Text, DateTime, ForeignKey,
    UniqueConstraint, CheckConstraint, func,
)
from sqlalchemy.orm import relationship

from app.db import Base


class ValoracionClub(Base):
    __tablename__ = "valoracion_club"
    __table_args__ = (
        UniqueConstraint("usuario_id", "club_id", name="uq_usuario_club"),
        CheckConstraint("puntuacion_general BETWEEN 1 AND 5", name="chk_val_puntuacion_general"),
    )

    id = Column(BigInteger, primary_key=True, index=True)
    usuario_id = Column(BigInteger, ForeignKey("usuario.id", ondelete="CASCADE"), nullable=False, index=True)
    club_id = Column(BigInteger, ForeignKey("club.id", ondelete="CASCADE"), nullable=False, index=True)

    puntuacion_general = Column(SmallInteger, nullable=False)
    puntuacion_vestuarios = Column(SmallInteger)
    puntuacion_parking = Column(SmallInteger)
    puntuacion_atencion = Column(SmallInteger)
    puntuacion_relacion_calidad_precio = Column(SmallInteger)

    comentario = Column(Text)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())
    fecha_actualizacion = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    usuario = relationship("Usuario", back_populates="valoraciones_club")
    club = relationship("Club", back_populates="valoraciones")
