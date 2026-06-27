import { useState, useEffect } from "react";
import { Loader2, ClipboardCheck, Brain, Download } from "lucide-react";
import Layout from "../components/Layout";
import {
  listarTriajes,
  enviarEncuestaSUS,
  enviarEncuestaNASATLX,
  resumenEncuestas,
  exportarTriajesCSV,
} from "../api/endpoints";

const PREGUNTAS_SUS = [
  "Creo que usaría este sistema con frecuencia.",
  "Encontré el sistema innecesariamente complejo.",
  "Pensé que el sistema era fácil de usar.",
  "Creo que necesitaría apoyo técnico para usar este sistema.",
  "Encontré que las funciones del sistema estaban bien integradas.",
  "Pensé que había demasiada inconsistencia en el sistema.",
  "Imagino que la mayoría aprendería a usarlo rápidamente.",
  "Encontré el sistema muy incómodo de usar.",
  "Me sentí muy confiado usando el sistema.",
  "Necesité aprender muchas cosas antes de poder usarlo.",
];

const DIMENSIONES_TLX = [
  { key: "demanda_mental", label: "Demanda mental" },
  { key: "demanda_temporal", label: "Demanda temporal (presión de tiempo)" },
  { key: "desempeno", label: "Desempeño percibido (éxito en la tarea)" },
  { key: "esfuerzo", label: "Esfuerzo requerido" },
  { key: "frustracion", label: "Nivel de frustración" },
  { key: "demanda_fisica", label: "Demanda física" },
];

export default function Resultados() {
  const [triajes, setTriajes] = useState([]);
  const [resumen, setResumen] = useState(null);
  const [cargando, setCargando] = useState(true);

  const cargarDatos = () => {
    Promise.all([listarTriajes(), resumenEncuestas()])
      .then(([t, r]) => {
        setTriajes(t);
        setResumen(r);
      })
      .finally(() => setCargando(false));
  };

  useEffect(() => {
    cargarDatos();
  }, []);

  const exportar = async () => {
    const data = await exportarTriajesCSV();
    const filas = data.datos;
    if (filas.length === 0) return;
    const encabezados = Object.keys(filas[0]);
    const csv = [
      encabezados.join(","),
      ...filas.map((f) => encabezados.map((h) => f[h] ?? "").join(",")),
    ].join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "triajes_clinica_campos.csv";
    a.click();
  };

  const metricas = calcularMetricas(triajes);

  return (
    <Layout>
      <div className="mb-7 flex items-start justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-semibold text-[var(--azul-noche)]">
            Resultados y evaluación
          </h1>
          <p className="text-[var(--texto-suave)] text-sm mt-1">
            Métricas agregadas, usabilidad (SUS) y carga cognitiva (NASA-TLX).
          </p>
        </div>
        <button
          onClick={exportar}
          className="flex items-center gap-2 text-sm font-medium text-[var(--acento)] border border-[var(--acento)]/30 px-4 py-2 rounded-lg hover:bg-[var(--acento)]/5 shrink-0"
        >
          <Download size={15} />
          Exportar CSV
        </button>
      </div>

      {cargando ? (
        <div className="flex items-center justify-center py-16">
          <Loader2 size={24} className="animate-spin text-[var(--acento)]" />
        </div>
      ) : (
        <div className="space-y-8">
          {/* Métricas agregadas */}
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <Metrica label="Total de triajes" valor={metricas.total} />
            <Metrica label="Tiempo promedio" valor={`${metricas.tiempoPromedio} min`} />
            <Metrica label="Concordancia con sugerencia" valor={`${metricas.concordancia}%`} />
            <Metrica
              label="Usabilidad SUS"
              valor={resumen?.SUS?.promedio ?? "—"}
              nota={resumen?.SUS?.interpretacion}
            />
          </div>

          <div className="grid lg:grid-cols-2 gap-6">
            <EncuestaSUS onEnviado={cargarDatos} />
            <EncuestaNASATLX onEnviado={cargarDatos} />
          </div>
        </div>
      )}
    </Layout>
  );
}

function Metrica({ label, valor, nota }) {
  return (
    <div className="bg-white rounded-xl border border-[var(--linea)] p-5">
      <p className="text-xs text-[var(--texto-suave)] mb-1">{label}</p>
      <p className="font-display text-2xl font-semibold text-[var(--azul-noche)]">{valor}</p>
      {nota && <p className="text-xs text-[var(--acento)] mt-1">{nota}</p>}
    </div>
  );
}

function calcularMetricas(triajes) {
  const total = triajes.length;
  const tiempos = triajes.map((t) => t.tiempo_clasificacion_min).filter((v) => v != null);
  const tiempoPromedio = tiempos.length
    ? (tiempos.reduce((a, b) => a + b, 0) / tiempos.length).toFixed(1)
    : "—";

  const conSugerencia = triajes.filter((t) => t.nivel_sugerido);
  const concuerdan = conSugerencia.filter((t) => t.nivel_sugerido === t.nivel_decidido);
  const concordancia = conSugerencia.length
    ? Math.round((concuerdan.length / conSugerencia.length) * 100)
    : 0;

  return { total, tiempoPromedio, concordancia };
}

function EncuestaSUS({ onEnviado }) {
  const [respuestas, setRespuestas] = useState(Array(10).fill(3));
  const [enviado, setEnviado] = useState(false);
  const [enviando, setEnviando] = useState(false);

  const enviar = async () => {
    setEnviando(true);
    try {
      await enviarEncuestaSUS(respuestas);
      setEnviado(true);
      onEnviado();
    } finally {
      setEnviando(false);
    }
  };

  return (
    <div className="bg-white rounded-xl border border-[var(--linea)] p-6">
      <div className="flex items-center gap-2 mb-1">
        <ClipboardCheck size={17} className="text-[var(--acento)]" />
        <h3 className="font-display text-base font-semibold text-[var(--azul-noche)]">
          Encuesta de usabilidad (SUS)
        </h3>
      </div>
      <p className="text-xs text-[var(--texto-suave)] mb-4">
        1 = muy en desacuerdo · 5 = muy de acuerdo
      </p>

      {enviado ? (
        <p className="text-sm text-[var(--riesgo-bajo)] bg-[var(--riesgo-bajo-bg)] rounded-lg px-3 py-2.5">
          ✓ Encuesta enviada. Gracias por tu retroalimentación.
        </p>
      ) : (
        <>
          <div className="space-y-3 max-h-80 overflow-y-auto pr-1">
            {PREGUNTAS_SUS.map((pregunta, i) => (
              <div key={i}>
                <p className="text-xs text-[var(--texto)] mb-1.5">{i + 1}. {pregunta}</p>
                <div className="flex gap-1.5">
                  {[1, 2, 3, 4, 5].map((valor) => (
                    <button
                      key={valor}
                      onClick={() => {
                        const nuevas = [...respuestas];
                        nuevas[i] = valor;
                        setRespuestas(nuevas);
                      }}
                      className={`w-8 h-8 rounded-md text-xs font-medium border transition-colors ${
                        respuestas[i] === valor
                          ? "bg-[var(--acento)] text-white border-[var(--acento)]"
                          : "border-[var(--linea)] text-[var(--texto-suave)]"
                      }`}
                    >
                      {valor}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
          <button
            onClick={enviar}
            disabled={enviando}
            className="w-full mt-4 bg-[var(--azul-noche)] text-white text-sm font-medium py-2.5 rounded-lg disabled:opacity-60"
          >
            {enviando ? "Enviando..." : "Enviar encuesta SUS"}
          </button>
        </>
      )}
    </div>
  );
}

function EncuestaNASATLX({ onEnviado }) {
  const [valores, setValores] = useState(
    DIMENSIONES_TLX.reduce((acc, d) => ({ ...acc, [d.key]: 50 }), {})
  );
  const [enviado, setEnviado] = useState(false);
  const [enviando, setEnviando] = useState(false);

  const enviar = async () => {
    setEnviando(true);
    try {
      await enviarEncuestaNASATLX(valores);
      setEnviado(true);
      onEnviado();
    } finally {
      setEnviando(false);
    }
  };

  return (
    <div className="bg-white rounded-xl border border-[var(--linea)] p-6">
      <div className="flex items-center gap-2 mb-1">
        <Brain size={17} className="text-[var(--acento)]" />
        <h3 className="font-display text-base font-semibold text-[var(--azul-noche)]">
          Carga cognitiva (NASA-TLX breve)
        </h3>
      </div>
      <p className="text-xs text-[var(--texto-suave)] mb-4">Escala de 0 (muy bajo) a 100 (muy alto)</p>

      {enviado ? (
        <p className="text-sm text-[var(--riesgo-bajo)] bg-[var(--riesgo-bajo-bg)] rounded-lg px-3 py-2.5">
          ✓ Encuesta enviada. Gracias por tu retroalimentación.
        </p>
      ) : (
        <>
          <div className="space-y-4">
            {DIMENSIONES_TLX.map((d) => (
              <div key={d.key}>
                <div className="flex justify-between text-xs mb-1.5">
                  <span className="text-[var(--texto)]">{d.label}</span>
                  <span className="font-semibold text-[var(--acento)]">{valores[d.key]}</span>
                </div>
                <input
                  type="range" min="0" max="100" step="5"
                  value={valores[d.key]}
                  onChange={(e) => setValores((v) => ({ ...v, [d.key]: Number(e.target.value) }))}
                  className="w-full accent-[var(--acento)]"
                />
              </div>
            ))}
          </div>
          <button
            onClick={enviar}
            disabled={enviando}
            className="w-full mt-5 bg-[var(--azul-noche)] text-white text-sm font-medium py-2.5 rounded-lg disabled:opacity-60"
          >
            {enviando ? "Enviando..." : "Enviar encuesta NASA-TLX"}
          </button>
        </>
      )}
    </div>
  );
}
