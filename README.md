# Sistema de Triaje Inteligente · Clínica Campos

Sistema web basado en algoritmos de aprendizaje supervisado (XGBoost y Random
Forest) para la predicción de riesgo clínico y priorización del triaje en el
servicio de urgencias de la Clínica Campos, San Vicente de Cañete.

Proyecto desarrollado en el marco del curso de Investigación Científica —
Escuela Profesional de Ingeniería de Sistemas, Universidad Nacional de Cañete (2026).

> **Autor:** Luis Guillermo Huarcaya Tito

---

## ¿Qué hace este sistema?

El personal de triaje ingresa los datos clínicos básicos de un paciente
(signos vitales, motivo de consulta, edad, comorbilidades) y el sistema
sugiere un nivel de prioridad —**bajo, medio o alto**— junto con los
factores clínicos que más influyeron en esa sugerencia (mecanismo de
explicabilidad / XAI). La decisión final siempre queda en manos del
profesional de triaje; el sistema es una herramienta de apoyo, no un
reemplazo del criterio clínico.

El sistema también registra los tiempos de clasificación y permite recolectar
encuestas de usabilidad (SUS) y carga cognitiva (NASA-TLX breve), insumos
necesarios para el análisis estadístico de la investigación (prueba t de
Student para tiempos, prueba de McNemar para precisión).

## Capturas de pantalla

| Login | Evaluación de triaje |
|---|---|
| Pantalla de acceso del personal | Formulario + predicción + explicabilidad |

| Historial | Resultados y encuestas |
|---|---|
| Registro de triajes realizados | Métricas agregadas + SUS + NASA-TLX |

*(agrega tus propias capturas en `docs/screenshots/` y enlázalas aquí)*

## Arquitectura

```
┌─────────────────────────────┐
│  FRONTEND (React + Vite)    │
│  Login · Triaje · Historial │
│  Resultados (encuestas)     │
└──────────────┬───────────────┘
               │ REST API (JSON, JWT)
┌──────────────▼───────────────┐
│  BACKEND (FastAPI)           │
│  /auth  /predict  /pacientes │
│  /triajes  /encuestas        │
└──────────────┬───────────────┘
               │
   ┌───────────┴────────────┐
   │                        │
┌──▼─────────────┐  ┌───────▼────────┐
│ Modelos ML      │  │ Base de datos  │
│ XGBoost         │  │ SQLite         │
│ Random Forest   │  │ (pacientes,    │
│ + explicabilidad│  │  triajes,      │
└─────────────────┘  │  encuestas)    │
                      └────────────────┘
```

## Estructura del repositorio

```
sistema-triaje-clinica-campos/
├── backend/
│   ├── app/
│   │   ├── main.py              # punto de entrada FastAPI
│   │   ├── auth.py              # JWT + hashing de contraseñas
│   │   ├── database.py          # configuración SQLAlchemy
│   │   ├── models/
│   │   │   ├── db_models.py     # tablas (Usuario, Paciente, Triaje, Encuesta)
│   │   │   └── schemas.py       # esquemas Pydantic de la API
│   │   ├── routers/             # auth, predict, triaje, encuesta
│   │   └── ml/
│   │       ├── train_model.py   # entrenamiento y comparación de modelos
│   │       ├── explain.py       # mecanismo de explicabilidad (XAI)
│   │       └── *.pkl            # modelos entrenados y encoders
│   ├── data/
│   │   ├── generar_dataset.py   # generador de datos sintéticos
│   │   └── triaje_historico.csv
│   ├── tests/
│   │   └── test_explain.py      # tests del módulo de explicabilidad
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/                # Login, Registro, Triaje, Historial, Resultados
│   │   ├── components/           # Layout, IndicadorRiesgo, FactoresExplicativos...
│   │   ├── context/AuthContext.jsx
│   │   └── api/                  # cliente Axios + endpoints
│   └── package.json
├── analysis/
│   ├── analizar_resultados.py    # pruebas t de Student y McNemar (pre/post)
│   └── resultados/
│       └── reporte_modelos.json  # métricas comparativas XGBoost vs Random Forest
└── docs/                          # documento de investigación, diagramas
```

## Cómo levantar el proyecto localmente

### Requisitos previos
- Python 3.10+
- Node.js 18+

### 1. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Si necesitas regenerar el dataset sintético o re-entrenar los modelos:

```bash
python3 data/generar_dataset.py
python3 app/ml/train_model.py
```

Levantar el servidor:

```bash
uvicorn app.main:app --reload
```

La API queda disponible en `http://localhost:8000`, con documentación
interactiva automática en `http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env     # ajusta VITE_API_URL si el backend corre en otro host
npm run dev
```

La aplicación queda disponible en `http://localhost:5173`.

### 3. Primer uso

1. Abre `http://localhost:5173/registro` y crea una cuenta de personal de triaje.
2. Inicia sesión.
3. Ve a **Nuevo triaje**, completa los datos del paciente y presiona
   "Obtener sugerencia de triaje".
4. Confirma el nivel de triaje a registrar (puede coincidir o no con la
   sugerencia del modelo).
5. Revisa el registro en **Historial** y las métricas en **Resultados**.

## Sobre los datos de entrenamiento

Este repositorio incluye un **dataset sintético** (`backend/data/triaje_historico.csv`)
generado con reglas clínicas inspiradas en escalas de alerta temprana tipo
NEWS2 (no aleatorio puro), pensado para que el sistema sea funcional de
inmediato y para fines de demostración académica.

Para usar datos reales de la clínica:
1. Reemplaza `backend/data/triaje_historico.csv` por tus datos históricos,
   manteniendo las mismas columnas.
2. Vuelve a ejecutar `python3 app/ml/train_model.py` para re-entrenar los
   modelos con los datos reales.

## Métricas de los modelos

Los resultados de la comparación entre XGBoost y Random Forest (accuracy,
validación cruzada, sensibilidad y especificidad por nivel de triaje) se
guardan automáticamente en `analysis/resultados/reporte_modelos.json` cada
vez que se ejecuta `train_model.py`. Estos valores alimentan directamente
la sección de resultados de la investigación.

## Análisis estadístico pre/post (McNemar y t-Student)

Una vez recolectados los datos de las fases pre y post implementación
(ver `Resultados → Exportar CSV` en el frontend, o el endpoint
`/triajes/exportar-csv`), guarda el archivo como
`analysis/triajes_exportados.csv` y ejecuta:

```bash
cd analysis
pip install -r requirements.txt
python3 analizar_resultados.py
```

El script calcula automáticamente:
- **Prueba t de Student** sobre los tiempos de clasificación (pre vs. post)
- **Prueba de McNemar** sobre la precisión del triaje, usando como
  referencia el criterio de un médico experto o el desenlace clínico a 24h

> ⚠️ Este CSV contiene datos de pacientes reales una vez en producción:
> no debe subirse a un repositorio público. El `.gitignore` ya lo excluye.

## Stack tecnológico

- **Backend:** FastAPI, SQLAlchemy, SQLite, scikit-learn, XGBoost, JWT (python-jose), bcrypt
- **Frontend:** React 19, Vite, React Router, Tailwind CSS v4, Axios, Lucide Icons
- **Análisis estadístico:** preparado para exportar a R o Excel (pruebas t de Student y McNemar)

## Consideraciones éticas

El sistema está diseñado conforme a lo descrito en la metodología de la
investigación: el consentimiento informado se gestiona fuera del sistema
(formulario físico/institucional), los pacientes se identifican por código
(no por nombre) dentro de la base de datos, y en toda la interfaz se enfatiza
que la sugerencia del modelo **no reemplaza el criterio clínico** del
profesional de triaje.

## Licencia

Proyecto académico desarrollado para fines de investigación científica.
