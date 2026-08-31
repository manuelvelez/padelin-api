from sqlalchemy import (
    Column, BigInteger, SmallInteger, Text, DateTime, ForeignKey,
    UniqueConstraint, CheckConstraint, func,
)
from sqlalchemy.orm import relationship

from app.db import Base


class PuntuacionPista(Base):
    __tablename__ = "puntuacion_pista"
    __table_args__ = (
        UniqueConstraint("usuario_id", "pista_id", name="uq_usuario_pista"),
        CheckConstraint("puntuacion_general BETWEEN 1 AND 5", name="chk_puntuacion_general"),
    )

    id = Column(BigInteger, primary_key=True, index=True)
    usuario_id = Column(BigInteger, ForeignKey("usuario.id", ondelete="CASCADE"), nullable=False, index=True)
    pista_id = Column(BigInteger, ForeignKey("pista.id", ondelete="CASCADE"), nullable=False, index=True)

    puntuacion_general = Column(SmallInteger, nullable=False)
    puntuacion_suelo = Column(SmallInteger)
    puntuacion_cristales = Column(SmallInteger)
    puntuacion_iluminacion = Column(SmallInteger)

    comentario = Column(Text)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())
    fecha_actualizacion = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    usuario = relationship("Usuario", back_populates="puntuaciones_pista")
    pista = relationship("Pista", back_populates="puntuaciones")
