import { useState, useEffect } from "react";
import { Loader2, ClipboardList } from "lucide-react";
import Layout from "../components/Layout";
import { listarTriajes } from "../api/endpoints";

const COLOR_NIVEL = {
  alto: "var(--riesgo-alto)",
  medio: "var(--riesgo-medio)",
  bajo: "var(--riesgo-bajo)",
};

export default function Historial() {
  const [triajes, setTriajes] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    listarTriajes()
      .then(setTriajes)
      .catch(() => setError("No se pudo cargar el historial de triajes."))
      .finally(() => setCargando(false));
  }, []);

  return (
    <Layout>
      <div className="mb-7">
        <h1 className="font-display text-3xl font-semibold text-[var(--azul-noche)]">
          Historial de triajes
        </h1>
        <p className="text-[var(--texto-suave)] text-sm mt-1">
          Registro de todas las evaluaciones realizadas en el sistema.
        </p>
      </div>

      {cargando && (
        <div className="flex items-center justify-center py-16">
          <Loader2 size={24} className="animate-spin text-[var(--acento)]" />
        </div>
      )}

      {error && (
        <p className="text-sm text-[var(--riesgo-alto)] bg-[var(--riesgo-alto-bg)] rounded-lg px-4 py-3">
          {error}
        </p>
      )}

      {!cargando && !error && triajes.length === 0 && (
        <div className="bg-white rounded-2xl border border-dashed border-[var(--linea)] p-12 text-center">
          <ClipboardList size={28} className="text-[var(--linea)] mb-3 mx-auto" />
          <p className="text-sm text-[var(--texto-suave)]">
            Aún no hay triajes registrados. Comienza una nueva evaluación.
          </p>
        </div>
      )}

      {!cargando && triajes.length > 0 && (
        <div className="bg-white rounded-2xl border border-[var(--linea)] overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-[var(--papel)] text-left text-xs uppercase tracking-wide text-[var(--texto-suave)]">
                <th className="px-5 py-3 font-medium">ID</th>
                <th className="px-5 py-3 font-medium">Motivo</th>
                <th className="px-5 py-3 font-medium">Fase</th>
                <th className="px-5 py-3 font-medium">Sugerido</th>
                <th className="px-5 py-3 font-medium">Decidido</th>
                <th className="px-5 py-3 font-medium">Tiempo (min)</th>
                <th className="px-5 py-3 font-medium">Fecha</th>
              </tr>
            </thead>
            <tbody>
              {triajes.map((t) => (
                <tr key={t.id} className="border-t border-[var(--linea)]">
                  <td className="px-5 py-3 text-[var(--texto-suave)]">#{t.id}</td>
                  <td className="px-5 py-3 capitalize">{t.motivo_consulta.replace(/_/g, " ")}</td>
                  <td className="px-5 py-3 capitalize text-[var(--texto-suave)]">{t.fase}</td>
                  <td className="px-5 py-3">
                    {t.nivel_sugerido && (
                      <Badge nivel={t.nivel_sugerido} />
                    )}
                  </td>
                  <td className="px-5 py-3">
                    <Badge nivel={t.nivel_decidido} />
                  </td>
                  <td className="px-5 py-3 text-[var(--texto-suave)]">
                    {t.tiempo_clasificacion_min ?? "—"}
                  </td>
                  <td className="px-5 py-3 text-[var(--texto-suave)] text-xs">
                    {new Date(t.creado_en).toLocaleString("es-PE")}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Layout>
  );
}

function Badge({ nivel }) {
  const color = COLOR_NIVEL[nivel] || "var(--texto-suave)";
  return (
    <span
      className="inline-block px-2.5 py-1 rounded-md text-xs font-medium capitalize"
      style={{ color, background: `${color}1A` }}
    >
      {nivel}
    </span>
  );
}
