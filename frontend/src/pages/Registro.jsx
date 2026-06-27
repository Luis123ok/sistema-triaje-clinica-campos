import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Activity, Lock, User, IdCard, Loader2 } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Registro() {
  const [nombre, setNombre] = useState("");
  const [usuario, setUsuario] = useState("");
  const [password, setPassword] = useState("");
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState("");
  const { registrarUsuario } = useAuth();
  const navigate = useNavigate();

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setCargando(true);
    try {
      await registrarUsuario(nombre, usuario, password);
      navigate("/triaje");
    } catch (err) {
      setError(err.response?.data?.detail || "No se pudo crear la cuenta.");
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
            Crear cuenta de personal
          </h1>
          <p className="text-sm text-[var(--texto-suave)] mt-1">Acceso al sistema de triaje</p>
        </div>

        <form
          onSubmit={onSubmit}
          className="bg-white rounded-2xl border border-[var(--linea)] p-7 space-y-4 shadow-[0_2px_12px_rgba(26,35,50,0.06)]"
        >
          <div>
            <label className="text-xs font-medium text-[var(--texto-suave)] mb-1.5 block">
              Nombre completo
            </label>
            <div className="relative">
              <IdCard size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--texto-suave)]" />
              <input
                type="text"
                value={nombre}
                onChange={(e) => setNombre(e.target.value)}
                required
                placeholder="ej: María Pérez"
                className="w-full pl-9 pr-3 py-2.5 rounded-lg border border-[var(--linea)] text-sm focus:border-[var(--acento)]"
              />
            </div>
          </div>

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
                placeholder="ej: triaje2"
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
                minLength={6}
                placeholder="Mínimo 6 caracteres"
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
            {cargando ? "Creando cuenta..." : "Crear cuenta"}
          </button>

          <p className="text-center text-xs text-[var(--texto-suave)]">
            ¿Ya tienes cuenta?{" "}
            <button
              type="button"
              onClick={() => navigate("/login")}
              className="text-[var(--acento)] font-medium hover:underline"
            >
              Iniciar sesión
            </button>
          </p>
        </form>
      </div>
    </div>
  );
}
