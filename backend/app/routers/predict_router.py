"""
Router de predicción: carga los modelos entrenados (XGBoost / RandomForest)
y expone el endpoint que el frontend usa al evaluar a un paciente.
"""

import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException

from app.auth import get_current_user
from app.ml.explain import explicar_prediccion
from app.models.schemas import DatosTriajeInput, PrediccionOutput, FactorExplicativo

router = APIRouter(prefix="/predict", tags=["Predicción"])

ML_DIR = Path(__file__).resolve().parent.parent / "ml"

# --- Carga de artefactos del modelo (una sola vez, al iniciar la app) ---
_modelos = {}
_motivo_encoder = None
_nivel_encoder = None
_feature_cols = None


def _cargar_artefactos():
    global _modelos, _motivo_encoder, _nivel_encoder, _feature_cols

    with open(ML_DIR / "xgboost_model.pkl", "rb") as f:
        _modelos["XGBoost"] = pickle.load(f)
    with open(ML_DIR / "randomforest_model.pkl", "rb") as f:
        _modelos["RandomForest"] = pickle.load(f)
    with open(ML_DIR / "motivo_encoder.pkl", "rb") as f:
        _motivo_encoder = pickle.load(f)
    with open(ML_DIR / "nivel_encoder.pkl", "rb") as f:
        _nivel_encoder = pickle.load(f)
    with open(ML_DIR / "feature_cols.json", "r") as f:
        _feature_cols = json.load(f)


try:
    _cargar_artefactos()
except FileNotFoundError:
    # Los modelos aún no fueron entrenados; el endpoint avisará al llamarse.
    pass


@router.post("", response_model=PrediccionOutput)
def predecir_triaje(
    datos: DatosTriajeInput,
    usuario=Depends(get_current_user),
):
    if not _modelos:
        raise HTTPException(
            status_code=503,
            detail="Los modelos aún no han sido entrenados. Ejecuta train_model.py primero.",
        )

    if datos.modelo not in _modelos:
        raise HTTPException(status_code=400, detail="Modelo no reconocido. Usa 'XGBoost' o 'RandomForest'.")

    if datos.motivo_consulta not in _motivo_encoder.classes_:
        raise HTTPException(
            status_code=400,
            detail=f"Motivo de consulta no reconocido. Valores válidos: {list(_motivo_encoder.classes_)}",
        )

    modelo = _modelos[datos.modelo]
    motivo_enc = int(_motivo_encoder.transform([datos.motivo_consulta])[0])

    fila = {
        "edad": datos.edad,
        "motivo_consulta_enc": motivo_enc,
        "frecuencia_cardiaca": datos.frecuencia_cardiaca,
        "frecuencia_respiratoria": datos.frecuencia_respiratoria,
        "presion_arterial_sistolica": datos.presion_arterial_sistolica,
        "saturacion_oxigeno": datos.saturacion_oxigeno,
        "hipertension": int(datos.hipertension),
        "diabetes": int(datos.diabetes),
    }
    X = pd.DataFrame([[fila[c] for c in _feature_cols]], columns=_feature_cols)

    pred_enc = modelo.predict(X)[0]
    proba = modelo.predict_proba(X)[0]
    nivel_sugerido = _nivel_encoder.inverse_transform([pred_enc])[0]
    confianza = float(np.max(proba))

    probabilidades = {
        nivel: round(float(p), 3)
        for nivel, p in zip(_nivel_encoder.classes_, proba)
    }

    # Explicabilidad: usamos las importancias globales del modelo,
    # combinadas con la anormalidad específica del paciente
    importancias_raw = dict(zip(_feature_cols, modelo.feature_importances_))
    paciente_dict = {
        "edad": datos.edad,
        "motivo_consulta": datos.motivo_consulta,
        "frecuencia_cardiaca": datos.frecuencia_cardiaca,
        "frecuencia_respiratoria": datos.frecuencia_respiratoria,
        "presion_arterial_sistolica": datos.presion_arterial_sistolica,
        "saturacion_oxigeno": datos.saturacion_oxigeno,
        "hipertension": int(datos.hipertension),
        "diabetes": int(datos.diabetes),
    }
    factores = explicar_prediccion(paciente_dict, importancias_raw, top_n=3)

    return PrediccionOutput(
        nivel_sugerido=nivel_sugerido,
        confianza=round(confianza, 3),
        probabilidades=probabilidades,
        factores_explicativos=[FactorExplicativo(**f) for f in factores],
        modelo_usado=datos.modelo,
    )


@router.get("/motivos-consulta")
def listar_motivos_consulta(usuario=Depends(get_current_user)):
    """Lista los motivos de consulta válidos, para poblar el <select> del frontend."""
    if _motivo_encoder is None:
        raise HTTPException(status_code=503, detail="Modelos no entrenados aún.")
    return {"motivos": list(_motivo_encoder.classes_)}
