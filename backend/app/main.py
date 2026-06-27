"""
Punto de entrada del backend del Sistema Web de Predicción de Riesgo
Clínico y Priorización del Triaje - Clínica Campos.

Para correr en desarrollo:
    cd backend
    uvicorn app.main:app --reload

Documentación interactiva automática en:
    http://localhost:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import auth_router, predict_router, triaje_router, encuesta_router

# Crea las tablas en la base de datos si no existen aún
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Triaje Inteligente - Clínica Campos",
    description=(
        "API para predicción de riesgo clínico y priorización del triaje "
        "mediante algoritmos de aprendizaje supervisado (XGBoost / Random Forest)."
    ),
    version="1.0.0",
)

# CORS abierto para desarrollo local del frontend React (ajustar en producción)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(predict_router.router)
app.include_router(triaje_router.router)
app.include_router(encuesta_router.router)


@app.get("/", tags=["Estado"])
def estado():
    return {
        "sistema": "Sistema de Triaje Inteligente - Clínica Campos",
        "estado": "operativo",
        "docs": "/docs",
    }
