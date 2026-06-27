"""
Generador de dataset sintético de triaje para la Clínica Campos.

Por qué sintético con reglas clínicas (no aleatorio puro):
Un dataset 100% aleatorio no tiene patrones que un modelo de ML pueda
aprender (el AUROC saldría ~0.5, como tirar una moneda). Para que XGBoost
y Random Forest tengan algo real que aprender -y que tus métricas de
sensibilidad/especificidad tengan sentido en la tesis- construimos los
casos con una lógica clínica basada en criterios reales de triaje
(similares a escalas como NEWS2/MEWS), y luego le agregamos ruido
controlado para simular la variabilidad e imperfección de los casos reales.

Salida: data/triaje_historico.csv (las columnas que tu metodología describe)
"""

import numpy as np
import pandas as pd

np.random.seed(42)

N = 280  # dentro del rango 200-300 que menciona tu metodología

MOTIVOS_CONSULTA = [
    "dolor_toracico", "dificultad_respiratoria", "trauma_leve",
    "fiebre", "dolor_abdominal", "cefalea", "herida_cortante",
    "mareo_sincope", "dolor_lumbar", "vomitos_diarrea",
    "reaccion_alergica", "control_rutinario"
]

# Peso de gravedad intrínseca de cada motivo (usado en el score, no es la única variable)
GRAVEDAD_MOTIVO = {
    "dolor_toracico": 3, "dificultad_respiratoria": 3, "mareo_sincope": 2,
    "reaccion_alergica": 2, "dolor_abdominal": 1.5, "trauma_leve": 1,
    "fiebre": 1, "herida_cortante": 1, "cefalea": 0.5,
    "dolor_lumbar": 0.5, "vomitos_diarrea": 0.5, "control_rutinario": 0
}


def generar_paciente():
    edad = int(np.clip(np.random.gamma(shape=2.2, scale=18) + 18, 18, 95))
    motivo = np.random.choice(MOTIVOS_CONSULTA)

    # Probabilidad de comorbilidades aumenta con la edad
    prob_comorb = 0.05 + (edad - 18) / 100
    hipertension = np.random.rand() < min(prob_comorb, 0.6)
    diabetes = np.random.rand() < min(prob_comorb * 0.7, 0.45)

    # Signos vitales base (rangos normales) con desviaciones según gravedad latente
    gravedad_base = GRAVEDAD_MOTIVO[motivo]
    # "gravedad oculta" del caso: combina motivo + edad + comorbilidades + algo de azar
    gravedad_oculta = (
        gravedad_base
        + (edad > 65) * 1.0
        + hipertension * 0.5
        + diabetes * 0.5
        + np.random.normal(0, 0.8)
    )

    fc = np.random.normal(78, 10) + gravedad_oculta * 6          # frecuencia cardíaca
    fr = np.random.normal(16, 3) + gravedad_oculta * 1.8          # frecuencia respiratoria
    pas = np.random.normal(120, 12) - gravedad_oculta * 4         # presión arterial sistólica
    spo2 = np.random.normal(97, 1.5) - gravedad_oculta * 1.3       # saturación O2

    fc = float(np.clip(fc, 45, 180))
    fr = float(np.clip(fr, 8, 45))
    pas = float(np.clip(pas, 70, 200))
    spo2 = float(np.clip(spo2, 75, 100))

    # --- Score de riesgo clínico estilo NEWS2 simplificado ---
    score = 0
    score += 3 if (fc > 130 or fc < 50) else 2 if (fc > 110) else 1 if (fc > 100 or fc < 55) else 0
    score += 3 if (fr > 30 or fr < 10) else 2 if (fr > 24) else 1 if (fr > 20) else 0
    score += 3 if pas < 90 else 2 if pas < 100 else 1 if pas < 110 else 0
    score += 3 if spo2 < 91 else 2 if spo2 < 94 else 1 if spo2 < 96 else 0
    score += gravedad_base
    score += 1 if edad > 75 else 0
    score += 0.5 if (hipertension or diabetes) else 0

    # Ruido de clasificación: simula que el triaje real no es perfecto
    score_observado = score + np.random.normal(0, 1.0)

    if score_observado >= 7:
        nivel = "alto"
    elif score_observado >= 3.5:
        nivel = "medio"
    else:
        nivel = "bajo"

    return {
        "edad": edad,
        "motivo_consulta": motivo,
        "frecuencia_cardiaca": round(fc, 1),
        "frecuencia_respiratoria": round(fr, 1),
        "presion_arterial_sistolica": round(pas, 1),
        "saturacion_oxigeno": round(spo2, 1),
        "hipertension": int(hipertension),
        "diabetes": int(diabetes),
        "nivel_triaje": nivel,
    }


def main():
    registros = [generar_paciente() for _ in range(N)]
    df = pd.DataFrame(registros)

    print("Distribución de niveles de triaje generados:")
    print(df["nivel_triaje"].value_counts())
    print("\nResumen de variables numéricas:")
    print(df.describe())

    df.to_csv("/home/claude/sistema-triaje-clinica-campos/backend/data/triaje_historico.csv", index=False)
    print("\n✅ Dataset guardado en backend/data/triaje_historico.csv")


if __name__ == "__main__":
    main()
