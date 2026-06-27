"""
Modelos de base de datos (tablas) para el sistema de triaje.

Tablas:
- Usuario: personal de triaje que inicia sesión en el sistema
- Paciente: registro mínimo del paciente evaluado (con código, no nombre real,
  por la confidencialidad que pide tu sección de ética)
- Triaje: cada evento de clasificación, guardando tanto la predicción del
  modelo como la decisión final del profesional (esto es clave para tus
  pruebas de McNemar y t-Student pre/post)
- Encuesta: respuestas de usabilidad (SUS) y carga cognitiva (NASA-TLX)
"""

from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship

from app.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    usuario = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    rol = Column(String, default="triaje")  # triaje | admin
    creado_en = Column(DateTime, default=datetime.utcnow)


class Paciente(Base):
    __tablename__ = "pacientes"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String, unique=True, index=True, nullable=False)  # ej: PAC-0001
    edad = Column(Integer, nullable=False)
    creado_en = Column(DateTime, default=datetime.utcnow)

    triajes = relationship("Triaje", back_populates="paciente")


class Triaje(Base):
    __tablename__ = "triajes"

    id = Column(Integer, primary_key=True, index=True)
    paciente_id = Column(Integer, ForeignKey("pacientes.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)

    # Fase del estudio: "pre" (sin sistema) o "post" (con sistema de apoyo)
    fase = Column(String, nullable=False, default="post")

    # Datos clínicos de entrada
    motivo_consulta = Column(String, nullable=False)
    frecuencia_cardiaca = Column(Float, nullable=False)
    frecuencia_respiratoria = Column(Float, nullable=False)
    presion_arterial_sistolica = Column(Float, nullable=False)
    saturacion_oxigeno = Column(Float, nullable=False)
    hipertension = Column(Boolean, default=False)
    diabetes = Column(Boolean, default=False)

    # Resultado del modelo
    modelo_usado = Column(String, nullable=True)       # "XGBoost" | "RandomForest"
    nivel_sugerido = Column(String, nullable=True)      # bajo | medio | alto
    confianza_modelo = Column(Float, nullable=True)
    factores_explicativos = Column(Text, nullable=True)  # JSON serializado

    # Decisión final del profesional (siempre prevalece, según tu metodología)
    nivel_decidido = Column(String, nullable=False)

    # Referencia para evaluar precisión (criterio médico experto / desenlace 24h)
    nivel_referencia = Column(String, nullable=True)

    # Tiempos (en minutos) desde llegada hasta asignación de nivel
    hora_llegada = Column(DateTime, default=datetime.utcnow)
    hora_clasificacion = Column(DateTime, nullable=True)
    tiempo_clasificacion_min = Column(Float, nullable=True)

    creado_en = Column(DateTime, default=datetime.utcnow)

    paciente = relationship("Paciente", back_populates="triajes")


class Encuesta(Base):
    __tablename__ = "encuestas"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    tipo = Column(String, nullable=False)  # "SUS" | "NASA-TLX"
    respuestas_json = Column(Text, nullable=False)  # respuestas individuales
    puntaje_total = Column(Float, nullable=True)
    creado_en = Column(DateTime, default=datetime.utcnow)
