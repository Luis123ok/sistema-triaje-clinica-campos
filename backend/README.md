# Backend · Sistema de Triaje Inteligente

API REST construida con FastAPI que sirve las predicciones de los modelos
de aprendizaje supervisado y persiste pacientes, triajes y encuestas.

## Instalación rápida

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Documentación interactiva: `http://localhost:8000/docs`

## Endpoints principales

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/auth/registrar` | Crea una cuenta de personal de triaje |
| POST | `/auth/login` | Inicia sesión y devuelve un JWT |
| POST | `/predict` | Devuelve nivel sugerido + explicabilidad para un paciente |
| GET | `/predict/motivos-consulta` | Lista los motivos de consulta válidos |
| POST | `/pacientes` | Registra un paciente (código autogenerado) |
| POST | `/triajes` | Registra el resultado de un triaje (sugerido + decidido) |
| GET | `/triajes/exportar-csv` | Exporta todos los triajes para análisis estadístico |
| POST | `/encuestas/sus` | Registra una respuesta de la escala SUS |
| POST | `/encuestas/nasa-tlx` | Registra una respuesta de NASA-TLX breve |
| GET | `/encuestas/resumen` | Promedios agregados de usabilidad y carga cognitiva |

Todos los endpoints salvo `/auth/*` requieren el header
`Authorization: Bearer <token>`.

## Re-entrenar los modelos

```bash
python3 data/generar_dataset.py     # genera/regenera el dataset
python3 app/ml/train_model.py       # entrena XGBoost y Random Forest
```

Esto sobrescribe los archivos `.pkl` en `app/ml/` y el reporte de métricas
en `analysis/resultados/reporte_modelos.json`.

## Variables de configuración

La clave JWT (`SECRET_KEY` en `app/auth.py`) está hardcodeada para
desarrollo. **Antes de un despliegue real**, muévela a una variable de
entorno y genera una clave aleatoria nueva.
