"""
Router de pacientes y triajes.

Este es el módulo que va construyendo la base de datos que después vas a
exportar para correr tus pruebas de McNemar y t-Student (pre vs post) y
calcular sensibilidad/especificidad de los modelos en condiciones reales.
"""

import json
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models.db_models import Paciente, Triaje
from app.models.schemas import (
    PacienteCreate, PacienteOut, TriajeCreate, TriajeOut
)

router = APIRouter(tags=["Pacientes y Triajes"])


@router.post("/pacientes", response_model=PacienteOut)
def crear_paciente(
    datos: PacienteCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    ultimo = db.query(Paciente).order_by(Paciente.id.desc()).first()
    siguiente_num = (ultimo.id + 1) if ultimo else 1
    codigo = f"PAC-{siguiente_num:04d}"

    paciente = Paciente(codigo=codigo, edad=datos.edad)
    db.add(paciente)
    db.commit()
    db.refresh(paciente)
    return paciente


@router.get("/pacientes", response_model=List[PacienteOut])
def listar_pacientes(
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    return db.query(Paciente).order_by(Paciente.id.desc()).all()


@router.post("/triajes", response_model=TriajeOut)
def registrar_triaje(
    datos: TriajeCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    paciente = db.query(Paciente).filter(Paciente.id == datos.paciente_id).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    hora_llegada = datos.hora_llegada or datetime.utcnow()
    hora_clasificacion = datos.hora_clasificacion or datetime.utcnow()
    tiempo_min = datos.tiempo_clasificacion_min
    if tiempo_min is None:
        tiempo_min = (hora_clasificacion - hora_llegada).total_seconds() / 60

    triaje = Triaje(
        paciente_id=datos.paciente_id,
        usuario_id=usuario.id,
        fase=datos.fase,
        motivo_consulta=datos.motivo_consulta,
        frecuencia_cardiaca=datos.frecuencia_cardiaca,
        frecuencia_respiratoria=datos.frecuencia_respiratoria,
        presion_arterial_sistolica=datos.presion_arterial_sistolica,
        saturacion_oxigeno=datos.saturacion_oxigeno,
        hipertension=datos.hipertension,
        diabetes=datos.diabetes,
        modelo_usado=datos.modelo_usado,
        nivel_sugerido=datos.nivel_sugerido,
        confianza_modelo=datos.confianza_modelo,
        factores_explicativos=datos.factores_explicativos,
        nivel_decidido=datos.nivel_decidido,
        nivel_referencia=datos.nivel_referencia,
        hora_llegada=hora_llegada,
        hora_clasificacion=hora_clasificacion,
        tiempo_clasificacion_min=round(tiempo_min, 2),
    )
    db.add(triaje)
    db.commit()
    db.refresh(triaje)
    return triaje


@router.get("/triajes", response_model=List[TriajeOut])
def listar_triajes(
    fase: Optional[str] = None,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    query = db.query(Triaje)
    if fase:
        query = query.filter(Triaje.fase == fase)
    return query.order_by(Triaje.id.desc()).all()


@router.get("/triajes/exportar-csv")
def exportar_triajes_csv(
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """
    Exporta todos los triajes registrados en formato apto para análisis
    estadístico (R / Excel): una fila por triaje, con fase, tiempos,
    nivel sugerido vs decidido vs referencia.
    """
    triajes = db.query(Triaje).order_by(Triaje.id).all()
    filas = []
    for t in triajes:
        filas.append({
            "id": t.id,
            "paciente_id": t.paciente_id,
            "fase": t.fase,
            "motivo_consulta": t.motivo_consulta,
            "modelo_usado": t.modelo_usado,
            "nivel_sugerido": t.nivel_sugerido,
            "nivel_decidido": t.nivel_decidido,
            "nivel_referencia": t.nivel_referencia,
            "acierto": (
                int(t.nivel_decidido == t.nivel_referencia)
                if t.nivel_referencia else None
            ),
            "tiempo_clasificacion_min": t.tiempo_clasificacion_min,
            "creado_en": t.creado_en.isoformat() if t.creado_en else None,
        })
    return {"total": len(filas), "datos": filas}
