"""
Mecanismo simple de explicabilidad (XAI) para el sistema de triaje.

Tu metodología pide: "mostrando en pantalla cuáles fueron los dos o tres
factores que más influyeron en la predicción". Aquí usamos las feature
importances del modelo (globales, ya calculadas al entrenar) combinadas
con cuánto se aleja cada valor del paciente respecto al rango normal
clínico. Esto da una explicación local, específica al paciente, sin
necesitar librerías pesadas como SHAP (que también podrías incorporar
después si tu profesor pide algo más sofisticado).
"""

from typing import Dict, List

# Rangos clínicos normales de referencia, usados para medir "qué tan anormal"
# está cada signo vital del paciente evaluado.
RANGOS_NORMALES = {
    "frecuencia_cardiaca": (60, 100),
    "frecuencia_respiratoria": (12, 20),
    "presion_arterial_sistolica": (90, 130),
    "saturacion_oxigeno": (95, 100),
    "edad": (18, 65),
}

ETIQUETAS_LEGIBLES = {
    "frecuencia_cardiaca": "Frecuencia cardíaca",
    "frecuencia_respiratoria": "Frecuencia respiratoria",
    "presion_arterial_sistolica": "Presión arterial sistólica",
    "saturacion_oxigeno": "Saturación de oxígeno",
    "edad": "Edad del paciente",
    "hipertension": "Antecedente de hipertensión",
    "diabetes": "Antecedente de diabetes",
    "motivo_consulta": "Motivo de consulta",
}


def _desviacion_normalizada(variable: str, valor: float) -> float:
    """Qué tan lejos está el valor del rango normal, en escala 0 a 1+."""
    if variable not in RANGOS_NORMALES:
        return 0.0
    bajo, alto = RANGOS_NORMALES[variable]
    rango = alto - bajo
    if valor < bajo:
        return (bajo - valor) / rango
    if valor > alto:
        return (valor - alto) / rango
    return 0.0


def explicar_prediccion(
    paciente: Dict,
    feature_importances: Dict[str, float],
    top_n: int = 3,
) -> List[Dict]:
    """
    Combina la importancia global del modelo con la anormalidad específica
    del paciente para identificar los factores que más explican ESTA
    predicción en particular (no solo la importancia general del modelo).
    """
    contribuciones = []

    for variable, importancia in feature_importances.items():
        if variable in ("motivo_consulta_enc",):
            variable_real = "motivo_consulta"
        else:
            variable_real = variable

        valor = paciente.get(variable_real)
        if valor is None:
            continue

        if variable_real in RANGOS_NORMALES:
            desviacion = _desviacion_normalizada(variable_real, valor)
            score_contribucion = importancia * (1 + desviacion)
            detalle = f"{ETIQUETAS_LEGIBLES.get(variable_real, variable_real)}: {valor}"
            if desviacion > 0:
                bajo, alto = RANGOS_NORMALES[variable_real]
                estado = "por debajo de" if valor < bajo else "por encima de"
                detalle += f" ({estado} el rango normal {bajo}-{alto})"
        elif variable_real in ("hipertension", "diabetes"):
            score_contribucion = importancia * (1.3 if valor == 1 else 0.3)
            detalle = f"{ETIQUETAS_LEGIBLES.get(variable_real)}: {'Sí' if valor == 1 else 'No'}"
        elif variable_real == "motivo_consulta":
            score_contribucion = importancia * 1.2
            detalle = f"Motivo de consulta: {valor.replace('_', ' ')}"
        else:
            score_contribucion = importancia
            detalle = f"{ETIQUETAS_LEGIBLES.get(variable_real, variable_real)}: {valor}"

        contribuciones.append({
            "variable": variable_real,
            "descripcion": detalle,
            "score": round(float(score_contribucion), 4),
        })

    contribuciones.sort(key=lambda x: x["score"], reverse=True)
    return contribuciones[:top_n]
