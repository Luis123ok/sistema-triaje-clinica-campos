import { createContext, useContext, useState, useCallback } from "react";
import * as authApi from "../api/endpoints";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(() => {
    const guardado = localStorage.getItem("triaje_usuario");
    return guardado ? JSON.parse(guardado) : null;
  });

  const iniciarSesion = useCallback(async (nombreUsuario, password) => {
    const data = await authApi.login(nombreUsuario, password);
    localStorage.setItem("triaje_token", data.access_token);
    const infoUsuario = { nombre: data.nombre, rol: data.rol };
    localStorage.setItem("triaje_usuario", JSON.stringify(infoUsuario));
    setUsuario(infoUsuario);
    return infoUsuario;
  }, []);

  const registrarUsuario = useCallback(async (nombre, nombreUsuario, password) => {
    const data = await authApi.registrar(nombre, nombreUsuario, password);
    localStorage.setItem("triaje_token", data.access_token);
    const infoUsuario = { nombre: data.nombre, rol: data.rol };
    localStorage.setItem("triaje_usuario", JSON.stringify(infoUsuario));
    setUsuario(infoUsuario);
    return infoUsuario;
  }, []);

  const cerrarSesion = useCallback(() => {
    localStorage.removeItem("triaje_token");
    localStorage.removeItem("triaje_usuario");
    setUsuario(null);
  }, []);

  return (
    <AuthContext.Provider value={{ usuario, iniciarSesion, registrarUsuario, cerrarSesion }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth debe usarse dentro de AuthProvider");
  return ctx;
}
