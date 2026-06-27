"""
Router de encuestas: System Usability Scale (SUS) y NASA-TLX breve.

Cálculo de puntaje SUS (método estándar):
- Ítems impares (1,3,5,7,9): puntaje = respuesta - 1
- Ítems pares (2,4,6,8,10): puntaje = 5 - respuesta
- Suma de los 10 ítems convertidos, multiplicada por 2.5 → escala 0-100

Cálculo de NASA-TLX breve: promedio simple de las 6 dimensiones (0-100),
sin ponderación por pares (versión simplificada, adecuada para el alcance
de esta tesis de pre-grado).
"""

import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models.db_models import Encuesta
from app.models.schemas import (
    EncuestaSUSInput, EncuestaNASATLXInput, EncuestaOut
)

router = APIRouter(prefix="/encuestas", tags=["Encuestas"])


def _calcular_puntaje_sus(respuestas: list) -> float:
    total = 0
    for i, r in enumerate(respuestas):
        posicion = i + 1  # 1-indexado
        if posicion % 2 == 1:  # impar
            total += (r - 1)
        else:  # par
            total += (5 - r)
    return round(total * 2.5, 2)


@router.post("/sus", response_model=EncuestaOut)
def registrar_encuesta_sus(
    datos: EncuestaSUSInput,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    puntaje = _calcular_puntaje_sus(datos.respuestas)
    encuesta = Encuesta(
        usuario_id=usuario.id,
        tipo="SUS",
        respuestas_json=json.dumps(datos.respuestas),
        puntaje_total=puntaje,
    )
    db.add(encuesta)
    db.commit()
    db.refresh(encuesta)
    return encuesta


@router.post("/nasa-tlx", response_model=EncuestaOut)
def registrar_encuesta_nasa_tlx(
    datos: EncuestaNASATLXInput,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    valores = [
        datos.demanda_mental, datos.demanda_temporal, datos.desempeno,
        datos.esfuerzo, datos.frustracion, datos.demanda_fisica,
    ]
    puntaje = round(sum(valores) / len(valores), 2)

    encuesta = Encuesta(
        usuario_id=usuario.id,
        tipo="NASA-TLX",
        respuestas_json=json.dumps(datos.dict()),
        puntaje_total=puntaje,
    )
    db.add(encuesta)
    db.commit()
    db.refresh(encuesta)
    return encuesta


@router.get("/resumen")
def resumen_encuestas(
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    sus = db.query(Encuesta).filter(Encuesta.tipo == "SUS").all()
    tlx = db.query(Encuesta).filter(Encuesta.tipo == "NASA-TLX").all()

    sus_prom = round(sum(e.puntaje_total for e in sus) / len(sus), 2) if sus else None
    tlx_prom = round(sum(e.puntaje_total for e in tlx) / len(tlx), 2) if tlx else None

    return {
        "SUS": {"n": len(sus), "promedio": sus_prom, "interpretacion": _interpretar_sus(sus_prom)},
        "NASA_TLX": {"n": len(tlx), "promedio": tlx_prom},
    }


def _interpretar_sus(puntaje):
    if puntaje is None:
        return None
    if puntaje >= 80:
        return "Excelente"
    if puntaje >= 68:
        return "Bueno (por encima del promedio)"
    if puntaje >= 51:
        return "Aceptable"
    return "Pobre - requiere revisión de usabilidad"
