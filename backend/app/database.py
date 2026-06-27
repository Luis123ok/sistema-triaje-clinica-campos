"""
Configuración de la base de datos.

Usamos SQLite para desarrollo y pruebas (sin instalación de servidor extra,
ideal para correr en la clínica con recursos limitados). El código está
escrito con SQLAlchemy, así que migrar a PostgreSQL en producción solo
requiere cambiar DATABASE_URL.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./triaje_clinica.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
