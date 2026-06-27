import { NavLink, useNavigate } from "react-router-dom";
import { Activity, LayoutDashboard, ClipboardPlus, LineChart, LogOut } from "lucide-react";
import { useAuth } from "../context/AuthContext";

const navItems = [
  { to: "/triaje", label: "Nuevo triaje", icon: ClipboardPlus },
  { to: "/historial", label: "Historial", icon: LayoutDashboard },
  { to: "/resultados", label: "Resultados", icon: LineChart },
];

export default function Layout({ children }) {
  const { usuario, cerrarSesion } = useAuth();
  const navigate = useNavigate();

  const salir = () => {
    cerrarSesion();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-papel-textura flex flex-col">
      <header className="bg-[var(--azul-noche)] text-white">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-[var(--acento)] flex items-center justify-center">
              <Activity size={20} strokeWidth={2.5} />
            </div>
            <div>
              <p className="font-display text-lg leading-none tracking-tight">Triaje Inteligente</p>
              <p className="text-[11px] text-white/55 leading-none mt-0.5">Clínica Campos · San Vicente de Cañete</p>
            </div>
          </div>

          <nav className="hidden md:flex items-center gap-1">
            {navItems.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  `flex items-center gap-2 px-3.5 py-2 rounded-md text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-white/10 text-white"
                      : "text-white/65 hover:text-white hover:bg-white/5"
                  }`
                }
              >
                <Icon size={16} />
                {label}
              </NavLink>
            ))}
          </nav>

          <div className="flex items-center gap-3">
            {usuario && (
              <span className="hidden sm:block text-sm text-white/70">{usuario.nombre}</span>
            )}
            <button
              onClick={salir}
              className="flex items-center gap-1.5 text-sm text-white/65 hover:text-white px-2.5 py-1.5 rounded-md hover:bg-white/5 transition-colors"
            >
              <LogOut size={15} />
              <span className="hidden sm:inline">Salir</span>
            </button>
          </div>
        </div>

        {/* Nav móvil */}
        <nav className="md:hidden flex border-t border-white/10 overflow-x-auto">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex-1 flex flex-col items-center gap-1 py-2.5 text-[11px] font-medium ${
                  isActive ? "text-white bg-white/10" : "text-white/55"
                }`
              }
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>
      </header>

      <main className="flex-1 max-w-6xl w-full mx-auto px-6 py-8">{children}</main>

      <footer className="text-center text-xs text-[var(--texto-suave)] py-6 border-t border-[var(--linea)]">
        Sistema desarrollado para investigación científica · Universidad Nacional de Cañete · 2026
      </footer>
    </div>
  );
}
