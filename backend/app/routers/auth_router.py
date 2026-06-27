"""Router de autenticación: registro y login del personal de triaje."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import create_access_token, hash_password, verify_password
from app.database import get_db
from app.models.db_models import Usuario
from app.models.schemas import Token, UsuarioCreate, UsuarioLogin

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/registrar", response_model=Token, status_code=status.HTTP_201_CREATED)
def registrar_usuario(datos: UsuarioCreate, db: Session = Depends(get_db)):
    existente = db.query(Usuario).filter(Usuario.usuario == datos.usuario).first()
    if existente:
        raise HTTPException(status_code=400, detail="El usuario ya existe")

    nuevo_usuario = Usuario(
        nombre=datos.nombre,
        usuario=datos.usuario,
        password_hash=hash_password(datos.password),
        rol=datos.rol,
    )
    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)

    token = create_access_token({"sub": nuevo_usuario.usuario, "rol": nuevo_usuario.rol})
    return Token(access_token=token, nombre=nuevo_usuario.nombre, rol=nuevo_usuario.rol)


@router.post("/login", response_model=Token)
def login(datos: UsuarioLogin, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.usuario == datos.usuario).first()
    if not usuario or not verify_password(datos.password, usuario.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
        )

    token = create_access_token({"sub": usuario.usuario, "rol": usuario.rol})
    return Token(access_token=token, nombre=usuario.nombre, rol=usuario.rol)
