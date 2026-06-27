"""
Tests unitarios del módulo de explicabilidad (XAI).

Ejecutar con: pytest tests/ (desde la carpeta backend/, con el venv activo)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.ml.explain import explicar_prediccion, _desviacion_normalizada


def test_desviacion_normalizada_dentro_de_rango():
    # Un valor dentro del rango normal no debería aportar desviación
    assert _desviacion_normalizada("frecuencia_cardiaca", 80) == 0.0


def test_desviacion_normalizada_fuera_de_rango():
    # Un valor por encima del rango normal debe dar una desviación positiva
    desviacion = _desviacion_normalizada("frecuencia_cardiaca", 140)
    assert desviacion > 0


def test_explicar_prediccion_devuelve_top_n():
    paciente = {
        "edad": 70,
        "motivo_consulta": "dolor_toracico",
        "frecuencia_cardiaca": 130,
        "frecuencia_respiratoria": 28,
        "presion_arterial_sistolica": 85,
        "saturacion_oxigeno": 88,
        "hipertension": 1,
        "diabetes": 0,
    }
    importancias = {
        "edad": 0.1,
        "motivo_consulta_enc": 0.15,
        "frecuencia_cardiaca": 0.25,
        "frecuencia_respiratoria": 0.2,
        "presion_arterial_sistolica": 0.15,
        "saturacion_oxigeno": 0.1,
        "hipertension": 0.03,
        "diabetes": 0.02,
    }
    factores = explicar_prediccion(paciente, importancias, top_n=3)

    assert len(factores) == 3
    # Los factores deben venir ordenados de mayor a menor score
    scores = [f["score"] for f in factores]
    assert scores == sorted(scores, reverse=True)
    # Cada factor debe tener una descripción legible, no solo el nombre crudo
    for f in factores:
        assert "descripcion" in f and len(f["descripcion"]) > 0


def test_explicar_prediccion_paciente_normal_no_destaca_anormalidad():
    paciente = {
        "edad": 30,
        "motivo_consulta": "control_rutinario",
        "frecuencia_cardiaca": 75,
        "frecuencia_respiratoria": 16,
        "presion_arterial_sistolica": 115,
        "saturacion_oxigeno": 98,
        "hipertension": 0,
        "diabetes": 0,
    }
    importancias = {
        "frecuencia_cardiaca": 0.3,
        "frecuencia_respiratoria": 0.3,
        "saturacion_oxigeno": 0.4,
    }
    factores = explicar_prediccion(paciente, importancias, top_n=3)
    for f in factores:
        assert "por debajo" not in f["descripcion"]
        assert "por encima" not in f["descripcion"]


if __name__ == "__main__":
    test_desviacion_normalizada_dentro_de_rango()
    test_desviacion_normalizada_fuera_de_rango()
    test_explicar_prediccion_devuelve_top_n()
    test_explicar_prediccion_paciente_normal_no_destaca_anormalidad()
    print("✅ Todos los tests pasaron")
