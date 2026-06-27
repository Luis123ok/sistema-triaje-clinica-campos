import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Activity, Lock, User, Loader2 } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const [usuario, setUsuario] = useState("");
  const [password, setPassword] = useState("");
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState("");
  const { iniciarSesion } = useAuth();
  const navigate = useNavigate();

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setCargando(true);
    try {
      await iniciarSesion(usuario, password);
      navigate("/triaje");
    } catch (err) {
      setError(
        err.response?.data?.detail || "No se pudo iniciar sesión. Verifica tus credenciales."
      );
    } finally {
      setCargando(false);
    }
  };

  return (
    <div className="min-h-screen bg-papel-textura flex items-center justify-center px-6">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <div className="w-14 h-14 rounded-2xl bg-[var(--azul-noche)] flex items-center justify-center mx-auto mb-4">
            <Activity size={28} className="text-white" strokeWidth={2.5} />
          </div>
          <h1 className="font-display text-2xl font-semibold text-[var(--azul-noche)]">
            Sistema de Triaje Inteligente
          </h1>
          <p className="text-sm text-[var(--texto-suave)] mt-1">
            Clínica Campos · San Vicente de Cañete
          </p>
        </div>

        <form
          onSubmit={onSubmit}
          className="bg-white rounded-2xl border border-[var(--linea)] p-7 space-y-4 shadow-[0_2px_12px_rgba(26,35,50,0.06)]"
        >
          <div>
            <label className="text-xs font-medium text-[var(--texto-suave)] mb-1.5 block">
              Usuario
            </label>
            <div className="relative">
              <User size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--texto-suave)]" />
              <input
                type="text"
                value={usuario}
                onChange={(e) => setUsuario(e.target.value)}
                required
                placeholder="ej: triaje1"
                className="w-full pl-9 pr-3 py-2.5 rounded-lg border border-[var(--linea)] text-sm focus:border-[var(--acento)]"
              />
            </div>
          </div>

          <div>
            <label className="text-xs font-medium text-[var(--texto-suave)] mb-1.5 block">
              Contraseña
            </label>
            <div className="relative">
              <Lock size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--texto-suave)]" />
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                placeholder="••••••••"
                className="w-full pl-9 pr-3 py-2.5 rounded-lg border border-[var(--linea)] text-sm focus:border-[var(--acento)]"
              />
            </div>
          </div>

          {error && (
            <p className="text-sm text-[var(--riesgo-alto)] bg-[var(--riesgo-alto-bg)] rounded-lg px-3 py-2">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={cargando}
            className="w-full bg-[var(--acento)] hover:bg-[var(--acento-hover)] text-white font-medium text-sm py-2.5 rounded-lg transition-colors flex items-center justify-center gap-2 disabled:opacity-60"
          >
            {cargando && <Loader2 size={15} className="animate-spin" />}
            {cargando ? "Ingresando..." : "Ingresar"}
          </button>

          <p className="text-center text-xs text-[var(--texto-suave)]">
            ¿No tienes cuenta?{" "}
            <button
              type="button"
              onClick={() => navigate("/registro")}
              className="text-[var(--acento)] font-medium hover:underline"
            >
              Crear cuenta de personal
            </button>
          </p>
        </form>
      </div>
    </div>
  );
}
