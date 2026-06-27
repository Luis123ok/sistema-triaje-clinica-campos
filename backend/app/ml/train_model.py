"""
Entrenamiento y comparación de XGBoost vs Random Forest para predicción
de nivel de triaje (bajo / medio / alto).

Qué hace este script:
1. Carga el dataset histórico (sintético por ahora, reemplazable por datos reales)
2. Codifica variables categóricas
3. Entrena ambos modelos con validación cruzada
4. Calcula sensibilidad, especificidad y % global de aciertos por clase
   (tal como pide tu metodología)
5. Guarda los modelos entrenados (.pkl) y el encoder para usarlos en la API
6. Guarda un reporte de métricas en analysis/resultados/

Nota sobre "sensibilidad y especificidad" en problema multiclase:
McNemar y sensibilidad/especificidad clásicas son binarias. Aquí las
calculamos en esquema "uno-contra-el-resto" por cada nivel de triaje
(bajo/medio/alto), que es el enfoque estándar para extender estas métricas
a clasificación multiclase, y es perfectamente defendible en una tesis.
"""

import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    classification_report, confusion_matrix, accuracy_score
)
from xgboost import XGBClassifier

BASE_DIR = Path("/home/claude/sistema-triaje-clinica-campos")
DATA_PATH = BASE_DIR / "backend" / "data" / "triaje_historico.csv"
ML_DIR = BASE_DIR / "backend" / "app" / "ml"
RESULTS_DIR = BASE_DIR / "analysis" / "resultados"
ML_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

FEATURE_COLS = [
    "edad", "motivo_consulta", "frecuencia_cardiaca",
    "frecuencia_respiratoria", "presion_arterial_sistolica",
    "saturacion_oxigeno", "hipertension", "diabetes"
]
TARGET_COL = "nivel_triaje"
NIVELES_ORDEN = ["bajo", "medio", "alto"]


def sensibilidad_especificidad_por_clase(y_true, y_pred, clases):
    """Calcula sensibilidad y especificidad uno-contra-resto por cada clase."""
    resultados = {}
    for clase in clases:
        y_true_bin = (y_true == clase).astype(int)
        y_pred_bin = (y_pred == clase).astype(int)
        tp = int(((y_true_bin == 1) & (y_pred_bin == 1)).sum())
        tn = int(((y_true_bin == 0) & (y_pred_bin == 0)).sum())
        fp = int(((y_true_bin == 0) & (y_pred_bin == 1)).sum())
        fn = int(((y_true_bin == 1) & (y_pred_bin == 0)).sum())
        sens = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        espec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        resultados[clase] = {
            "sensibilidad": round(sens, 3),
            "especificidad": round(espec, 3),
            "tp": tp, "tn": tn, "fp": fp, "fn": fn
        }
    return resultados


def main():
    df = pd.read_csv(DATA_PATH)
    print(f"Dataset cargado: {df.shape[0]} registros\n")

    # Codificación de variable categórica motivo_consulta
    motivo_encoder = LabelEncoder()
    df["motivo_consulta_enc"] = motivo_encoder.fit_transform(df["motivo_consulta"])

    nivel_encoder = LabelEncoder()
    nivel_encoder.fit(NIVELES_ORDEN)  # orden fijo: bajo=0, medio=1, alto=2
    df["nivel_enc"] = nivel_encoder.transform(df[TARGET_COL])

    feature_cols_model = [
        "edad", "motivo_consulta_enc", "frecuencia_cardiaca",
        "frecuencia_respiratoria", "presion_arterial_sistolica",
        "saturacion_oxigeno", "hipertension", "diabetes"
    ]
    X = df[feature_cols_model]
    y = df["nivel_enc"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    modelos = {
        "XGBoost": XGBClassifier(
            n_estimators=150, max_depth=4, learning_rate=0.1,
            objective="multi:softprob", num_class=3,
            random_state=42, eval_metric="mlogloss"
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=200, max_depth=6, random_state=42
        ),
    }

    reporte_final = {}

    for nombre, modelo in modelos.items():
        print(f"\n{'='*50}\nEntrenando {nombre}\n{'='*50}")
        modelo.fit(X_train, y_train)
        y_pred = modelo.predict(X_test)

        acc = accuracy_score(y_test, y_pred)
        cv_scores = cross_val_score(modelo, X, y, cv=5)

        y_test_labels = nivel_encoder.inverse_transform(y_test)
        y_pred_labels = nivel_encoder.inverse_transform(y_pred)

        sens_espec = sensibilidad_especificidad_por_clase(
            np.array(y_test_labels), np.array(y_pred_labels), NIVELES_ORDEN
        )

        print(f"Accuracy en test: {acc:.3f}")
        print(f"Accuracy CV (5-fold): {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")
        print("\nReporte de clasificación:")
        print(classification_report(y_test_labels, y_pred_labels, zero_division=0))
        print("Matriz de confusión:")
        print(confusion_matrix(y_test_labels, y_pred_labels, labels=NIVELES_ORDEN))
        print("\nSensibilidad / especificidad por clase:")
        for clase, m in sens_espec.items():
            print(f"  {clase}: sensibilidad={m['sensibilidad']}, especificidad={m['especificidad']}")

        # Guardar modelo
        modelo_path = ML_DIR / f"{nombre.lower()}_model.pkl"
        with open(modelo_path, "wb") as f:
            pickle.dump(modelo, f)
        print(f"\n✅ Modelo guardado en {modelo_path}")

        reporte_final[nombre] = {
            "accuracy_test": round(acc, 3),
            "accuracy_cv_mean": round(cv_scores.mean(), 3),
            "accuracy_cv_std": round(cv_scores.std(), 3),
            "sensibilidad_especificidad": sens_espec,
        }

    # Guardar encoders (necesarios para que la API traduzca inputs/outputs)
    with open(ML_DIR / "motivo_encoder.pkl", "wb") as f:
        pickle.dump(motivo_encoder, f)
    with open(ML_DIR / "nivel_encoder.pkl", "wb") as f:
        pickle.dump(nivel_encoder, f)
    with open(ML_DIR / "feature_cols.json", "w") as f:
        json.dump(feature_cols_model, f)

    with open(RESULTS_DIR / "reporte_modelos.json", "w", encoding="utf-8") as f:
        json.dump(reporte_final, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Reporte comparativo guardado en {RESULTS_DIR / 'reporte_modelos.json'}")
    print("\nMotivos de consulta codificados:", dict(zip(
        motivo_encoder.classes_, motivo_encoder.transform(motivo_encoder.classes_)
    )))


if __name__ == "__main__":
    main()
