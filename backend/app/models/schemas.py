"""
Esquemas Pydantic: definen la "forma" de los datos que entran y salen
de la API (esto es lo que FastAPI usa para validar automáticamente y
generar la documentación interactiva en /docs).
"""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


# ---------- Autenticación ----------

class UsuarioCreate(BaseModel):
    nombre: str
    usuario: str
    password: str
    rol: str = "triaje"


class UsuarioLogin(BaseModel):
    usuario: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    nombre: str
    rol: str


# ---------- Predicción de triaje ----------

class DatosTriajeInput(BaseModel):
    edad: int = Field(..., ge=18, le=120)
    motivo_consulta: str
    frecuencia_cardiaca: float = Field(..., ge=20, le=250)
    frecuencia_respiratoria: float = Field(..., ge=5, le=60)
    presion_arterial_sistolica: float = Field(..., ge=40, le=260)
    saturacion_oxigeno: float = Field(..., ge=50, le=100)
    hipertension: bool = False
    diabetes: bool = False
    modelo: str = Field(default="RandomForest", description="XGBoost | RandomForest")


class FactorExplicativo(BaseModel):
    variable: str
    descripcion: str
    score: float


class PrediccionOutput(BaseModel):
    nivel_sugerido: str
    confianza: float
    probabilidades: dict
    factores_explicativos: List[FactorExplicativo]
    modelo_usado: str


# ---------- Pacientes y Triajes ----------

class PacienteCreate(BaseModel):
    edad: int = Field(..., ge=18, le=120)


class PacienteOut(BaseModel):
    id: int
    codigo: str
    edad: int
    creado_en: datetime

    class Config:
        from_attributes = True


class TriajeCreate(BaseModel):
    paciente_id: int
    fase: str = Field(default="post", description="pre | post")
    motivo_consulta: str
    frecuencia_cardiaca: float
    frecuencia_respiratoria: float
    presion_arterial_sistolica: float
    saturacion_oxigeno: float
    hipertension: bool = False
    diabetes: bool = False
    modelo_usado: Optional[str] = None
    nivel_sugerido: Optional[str] = None
    confianza_modelo: Optional[float] = None
    factores_explicativos: Optional[str] = None
    nivel_decidido: str
    nivel_referencia: Optional[str] = None
    hora_llegada: Optional[datetime] = None
    hora_clasificacion: Optional[datetime] = None
    tiempo_clasificacion_min: Optional[float] = None


class TriajeOut(BaseModel):
    id: int
    paciente_id: int
    fase: str
    motivo_consulta: str
    nivel_sugerido: Optional[str]
    nivel_decidido: str
    nivel_referencia: Optional[str]
    tiempo_clasificacion_min: Optional[float]
    creado_en: datetime

    class Config:
        from_attributes = True


# ---------- Encuestas ----------

class EncuestaSUSInput(BaseModel):
    """10 ítems estándar de la escala SUS, cada uno de 1 (muy en desacuerdo)
    a 5 (muy de acuerdo)."""
    respuestas: List[int] = Field(..., min_length=10, max_length=10)


class EncuestaNASATLXInput(BaseModel):
    """Versión breve de NASA-TLX: 6 dimensiones, escala 0-100."""
    demanda_mental: int = Field(..., ge=0, le=100)
    demanda_temporal: int = Field(..., ge=0, le=100)
    desempeno: int = Field(..., ge=0, le=100)
    esfuerzo: int = Field(..., ge=0, le=100)
    frustracion: int = Field(..., ge=0, le=100)
    demanda_fisica: int = Field(..., ge=0, le=100)


class EncuestaOut(BaseModel):
    id: int
    tipo: str
    puntaje_total: Optional[float]
    creado_en: datetime

    class Config:
        from_attributes = True
