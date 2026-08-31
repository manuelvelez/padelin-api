from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.usuario import Usuario
from app.schemas.auth import UsuarioRegistro, UsuarioLogin, UsuarioOut, TokenResponse, RefreshRequest
from app.security import (
    hash_password, verificar_password, crear_access_token, crear_refresh_token,
    decodificar_token, obtener_usuario_actual,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def registrar(datos: UsuarioRegistro, db: Session = Depends(get_db)):
    if db.query(Usuario).filter(Usuario.email == datos.email).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El email ya está registrado")

    usuario = Usuario(email=datos.email, nombre=datos.nombre, password_hash=hash_password(datos.password))
    db.add(usuario)
    db.commit()
    db.refresh(usuario)

    return TokenResponse(
        access_token=crear_access_token(usuario.id),
        refresh_token=crear_refresh_token(usuario.id),
    )


@router.post("/login", response_model=TokenResponse)
def login(datos: UsuarioLogin, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.email == datos.email).first()
    credenciales_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Email o contraseña incorrectos"
    )
    if usuario is None or not verificar_password(datos.password, usuario.password_hash):
        raise credenciales_invalidas
    if not usuario.activo:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cuenta desactivada")

    return TokenResponse(
        access_token=crear_access_token(usuario.id),
        refresh_token=crear_refresh_token(usuario.id),
    )


@router.post("/refresh", response_model=TokenResponse)
def refrescar_token(datos: RefreshRequest, db: Session = Depends(get_db)):
    usuario_id = decodificar_token(datos.refresh_token, tipo_esperado="refresh")
    usuario = db.get(Usuario, usuario_id)
    if usuario is None or not usuario.activo:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado")

    return TokenResponse(
        access_token=crear_access_token(usuario.id),
        refresh_token=crear_refresh_token(usuario.id),
    )


@router.get("/me", response_model=UsuarioOut)
def usuario_actual(usuario: Usuario = Depends(obtener_usuario_actual)):
    return usuario
