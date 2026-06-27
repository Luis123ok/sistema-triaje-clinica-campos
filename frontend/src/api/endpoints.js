import api from "./client";

// --- Autenticación ---
export const login = (usuario, password) =>
  api.post("/auth/login", { usuario, password }).then((r) => r.data);

export const registrar = (nombre, usuario, password, rol = "triaje") =>
  api.post("/auth/registrar", { nombre, usuario, password, rol }).then((r) => r.data);

// --- Predicción ---
export const predecirTriaje = (datos) =>
  api.post("/predict", datos).then((r) => r.data);

export const obtenerMotivosConsulta = () =>
  api.get("/predict/motivos-consulta").then((r) => r.data.motivos);

// --- Pacientes ---
export const crearPaciente = (edad) =>
  api.post("/pacientes", { edad }).then((r) => r.data);

export const listarPacientes = () =>
  api.get("/pacientes").then((r) => r.data);

// --- Triajes ---
export const registrarTriaje = (datos) =>
  api.post("/triajes", datos).then((r) => r.data);

export const listarTriajes = (fase) =>
  api.get("/triajes", { params: fase ? { fase } : {} }).then((r) => r.data);

export const exportarTriajesCSV = () =>
  api.get("/triajes/exportar-csv").then((r) => r.data);

// --- Encuestas ---
export const enviarEncuestaSUS = (respuestas) =>
  api.post("/encuestas/sus", { respuestas }).then((r) => r.data);

export const enviarEncuestaNASATLX = (datos) =>
  api.post("/encuestas/nasa-tlx", datos).then((r) => r.data);

export const resumenEncuestas = () =>
  api.get("/encuestas/resumen").then((r) => r.data);
