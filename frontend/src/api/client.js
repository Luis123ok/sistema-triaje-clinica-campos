import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Adjunta el token JWT a cada petición si existe sesión activa
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("triaje_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Si el token expira o es inválido, limpia la sesión para forzar nuevo login
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("triaje_token");
      localStorage.removeItem("triaje_usuario");
    }
    return Promise.reject(error);
  }
);

export default api;
