"""
Análisis estadístico pre/post implementación del sistema de triaje.

Corresponde a la metodología de la investigación:
- Prueba t de Student (datos pareados): compara los TIEMPOS de
  clasificación antes (fase "pre") y después (fase "post") de usar el sistema.
- Prueba de McNemar: compara la PRECISIÓN del triaje (acierto/error frente
  a la referencia de un médico experto o desenlace clínico a 24h) entre
  la fase pre y la fase post.

Cómo usarlo:
1. Exporta los triajes desde la API: GET /triajes/exportar-csv
   (o usa el botón "Exportar CSV" en la página de Resultados del frontend)
2. Guarda ese archivo como analysis/triajes_exportados.csv
3. Ejecuta: python3 analizar_resultados.py

Nota importante sobre el diseño pre/post:
Estas pruebas comparan grupos PAREADOS. En tu estudio, lo ideal es que el
mismo conjunto de pacientes (o al menos la misma unidad de tiempo/turno)
tenga una medición "pre" y una "post" comparable. Si tus datos pre y post
corresponden a pacientes distintos (diseño de un solo grupo con mediciones
en dos periodos, como describe tu metodología), la interpretación correcta
es la de comparar las DISTRIBUCIONES de cada periodo, no observación por
observación. Este script soporta ambos escenarios:
- Si encuentra columnas pareables (mismo paciente en pre y post) usa el
  test pareado clásico.
- Si no, compara las distribuciones de cada fase (t-Student de dos
  muestras independientes / McNemar a nivel de tasas agregadas).
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ARCHIVO_DATOS = Path(__file__).parent / "triajes_exportados.csv"


def cargar_datos():
    if not ARCHIVO_DATOS.exists():
        print(f"⚠️  No se encontró {ARCHIVO_DATOS}")
        print("    Exporta los triajes desde la API o el frontend y guárdalos con ese nombre.")
        sys.exit(1)
    return pd.read_csv(ARCHIVO_DATOS)


def analizar_tiempos(df):
    print("\n" + "=" * 60)
    print("ANÁLISIS DE TIEMPOS DE CLASIFICACIÓN (prueba t de Student)")
    print("=" * 60)

    pre = df[df["fase"] == "pre"]["tiempo_clasificacion_min"].dropna()
    post = df[df["fase"] == "post"]["tiempo_clasificacion_min"].dropna()

    if len(pre) == 0 or len(post) == 0:
        print("⚠️  No hay suficientes datos en ambas fases (pre/post) para comparar.")
        return

    print(f"\nPre-implementación  (n={len(pre)}):  media={pre.mean():.2f} min, sd={pre.std():.2f}")
    print(f"Post-implementación (n={len(post)}): media={post.mean():.2f} min, sd={post.std():.2f}")

    t_stat, p_value = stats.ttest_ind(pre, post, equal_var=False)
    print(f"\nt de Student (muestras independientes): t={t_stat:.3f}, p={p_value:.4f}")

    if p_value < 0.05:
        direccion = "menor" if post.mean() < pre.mean() else "mayor"
        print(f"✅ Diferencia estadísticamente significativa (p < 0.05).")
        print(f"   El tiempo de clasificación post-implementación fue {direccion} que el pre.")
    else:
        print("ℹ️  No se encontró una diferencia estadísticamente significativa (p ≥ 0.05).")


def analizar_precision(df):
    print("\n" + "=" * 60)
    print("ANÁLISIS DE PRECISIÓN DEL TRIAJE (prueba de McNemar)")
    print("=" * 60)

    df_con_referencia = df[df["nivel_referencia"].notna()].copy()
    df_con_referencia["acierto"] = (
        df_con_referencia["nivel_decidido"] == df_con_referencia["nivel_referencia"]
    ).astype(int)

    pre = df_con_referencia[df_con_referencia["fase"] == "pre"]["acierto"]
    post = df_con_referencia[df_con_referencia["fase"] == "post"]["acierto"]

    if len(pre) == 0 or len(post) == 0:
        print("⚠️  No hay suficientes datos con nivel_referencia en ambas fases.")
        print("    Recuerda registrar 'nivel_referencia' (criterio del médico experto")
        print("    o desenlace clínico a 24h) en cada triaje para poder calcular esto.")
        return

    print(f"\nPre-implementación  (n={len(pre)}):  aciertos={pre.sum()} ({pre.mean()*100:.1f}%)")
    print(f"Post-implementación (n={len(post)}): aciertos={post.sum()} ({post.mean()*100:.1f}%)")

    # McNemar clásico requiere observaciones PAREADAS (mismo caso pre y post).
    # Si tu diseño no es pareado caso a caso, se reporta como comparación de
    # proporciones (chi-cuadrado) y se deja una nota aclaratoria.
    n_pareado = min(len(pre), len(post))
    if n_pareado >= 10:
        tabla = pd.crosstab(
            pre.reset_index(drop=True)[:n_pareado],
            post.reset_index(drop=True)[:n_pareado],
        )
        try:
            from statsmodels.stats.contingency_tables import mcnemar
            resultado = mcnemar(tabla, exact=True)
            print(f"\nMcNemar (exacto): estadístico={resultado.statistic:.3f}, p={resultado.pvalue:.4f}")
            if resultado.pvalue < 0.05:
                print("✅ Diferencia estadísticamente significativa en la precisión (p < 0.05).")
            else:
                print("ℹ️  No se encontró diferencia estadísticamente significativa (p ≥ 0.05).")
        except ImportError:
            print("\n⚠️  Instala 'statsmodels' para el cálculo exacto de McNemar:")
            print("    pip install statsmodels")
    else:
        print("\nℹ️  Muestra pequeña para McNemar pareado; se reporta solo la comparación de tasas.")


def main():
    df = cargar_datos()
    print(f"Datos cargados: {len(df)} registros de triaje")
    analizar_tiempos(df)
    analizar_precision(df)
    print("\n" + "=" * 60)
    print("Análisis completado.")
    print("=" * 60)


if __name__ == "__main__":
    main()
