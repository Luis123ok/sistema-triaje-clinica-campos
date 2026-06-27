# Frontend · Sistema de Triaje Inteligente

Interfaz web construida con React + Vite + Tailwind CSS para el personal
de triaje de la Clínica Campos.

## Instalación rápida

```bash
npm install
cp .env.example .env
npm run dev
```

La app queda disponible en `http://localhost:5173`. Asegúrate de tener el
backend corriendo en la URL indicada por `VITE_API_URL` (por defecto
`http://localhost:8000`).

## Páginas

| Ruta | Página | Descripción |
|---|---|---|
| `/login` | Login | Acceso del personal de triaje |
| `/registro` | Registro | Creación de cuenta de personal |
| `/triaje` | Evaluación de triaje | Formulario + predicción + explicabilidad |
| `/historial` | Historial | Listado de triajes registrados |
| `/resultados` | Resultados | Métricas agregadas + encuestas SUS / NASA-TLX |

## Estructura

```
src/
├── api/
│   ├── client.js       # instancia Axios con interceptor JWT
│   └── endpoints.js    # funciones de cada endpoint del backend
├── components/
│   ├── Layout.jsx              # header de navegación
│   ├── IndicadorRiesgo.jsx     # indicador visual + barra de probabilidades
│   ├── FactoresExplicativos.jsx
│   └── RutaProtegida.jsx       # guard de autenticación
├── context/AuthContext.jsx     # estado global de sesión
└── pages/
    ├── Login.jsx, Registro.jsx
    ├── Triaje.jsx               # página principal
    ├── Historial.jsx
    └── Resultados.jsx
```

## Sistema de diseño

Paleta y tipografía definidas en `src/index.css`:

- **Tipografía:** "Fraunces" (display, institucional) + "Inter" (datos/UI)
- **Color de niveles de riesgo:** terracota (alto), ámbar (medio), salvia (bajo)
- **Color de marca:** azul noche (`#1A2332`) + azul petróleo de acento (`#2D5C7A`)

## Build de producción

```bash
npm run build
```

Genera los archivos estáticos en `dist/`, listos para servir desde cualquier
hosting estático (Netlify, Vercel, Nginx, etc.). Recuerda configurar la
variable `VITE_API_URL` apuntando al backend en producción.
