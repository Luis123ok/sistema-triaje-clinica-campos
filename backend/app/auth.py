"""
Autenticación básica con usuario/contraseña y JWT.

Tu metodología pide "un sistema básico de inicio de sesión con contraseña",
así que esto cumple ese requisito sin sobre-ingeniería: hash seguro de
contraseñas con bcrypt + tokens JWT con expiración para las sesiones.
"""

from datetime import datetime, timedelta
from typing import Optional

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import Usuario

# En producción, esto debe ir en una variable de entorno, nunca en el código.
SECRET_KEY = "cambiar-esta-clave-en-produccion-clinica-campos-2026"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 horas, un turno típico

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# Usamos bcrypt directamente (sin passlib) para evitar un bug de
# compatibilidad de versiones entre passlib y bcrypt recientes.
_BCRYPT_MAX_BYTES = 72


def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_bytes = plain_password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
    return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> Usuario:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar la sesión. Inicia sesión nuevamente.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        usuario_nombre: Optional[str] = payload.get("sub")
        if usuario_nombre is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(Usuario).filter(Usuario.usuario == usuario_nombre).first()
    if user is None:
        raise credentials_exception
    return user
