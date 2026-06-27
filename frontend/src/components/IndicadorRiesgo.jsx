import { AlertTriangle, AlertCircle, CheckCircle2 } from "lucide-react";

const CONFIG_NIVEL = {
  alto: {
    color: "var(--riesgo-alto)",
    bg: "var(--riesgo-alto-bg)",
    icon: AlertTriangle,
    etiqueta: "Riesgo alto",
    descripcion: "Requiere atención prioritaria inmediata",
  },
  medio: {
    color: "var(--riesgo-medio)",
    bg: "var(--riesgo-medio-bg)",
    icon: AlertCircle,
    etiqueta: "Riesgo medio",
    descripcion: "Evaluación en el corto plazo",
  },
  bajo: {
    color: "var(--riesgo-bajo)",
    bg: "var(--riesgo-bajo-bg)",
    icon: CheckCircle2,
    etiqueta: "Riesgo bajo",
    descripcion: "Puede esperar atención de rutina",
  },
};

const ORDEN_NIVELES = ["bajo", "medio", "alto"];

export function IndicadorNivelRiesgo({ nivel, confianza, tamano = "grande" }) {
  const config = CONFIG_NIVEL[nivel] || CONFIG_NIVEL.medio;
  const Icon = config.icon;
  const esGrande = tamano === "grande";

  return (
    <div
      className={`rounded-2xl border-2 flex items-center gap-4 ${esGrande ? "p-6" : "p-4"}`}
      style={{ borderColor: config.color, background: config.bg }}
    >
      <div
        className={`rounded-full flex items-center justify-center shrink-0 ${esGrande ? "w-16 h-16" : "w-11 h-11"}`}
        style={{ background: config.color }}
      >
        <Icon size={esGrande ? 32 : 22} className="text-white" strokeWidth={2} />
      </div>
      <div>
        <p
          className={`font-display font-semibold leading-tight ${esGrande ? "text-2xl" : "text-base"}`}
          style={{ color: config.color }}
        >
          {config.etiqueta}
        </p>
        <p className={`text-[var(--texto-suave)] ${esGrande ? "text-sm mt-0.5" : "text-xs"}`}>
          {config.descripcion}
        </p>
        {confianza !== undefined && esGrande && (
          <p className="text-xs text-[var(--texto-suave)] mt-1.5">
            Confianza del modelo: <span className="font-semibold">{Math.round(confianza * 100)}%</span>
          </p>
        )}
      </div>
    </div>
  );
}

export function BarraProbabilidades({ probabilidades }) {
  return (
    <div className="space-y-2.5">
      {ORDEN_NIVELES.map((nivel) => {
        const valor = probabilidades[nivel] ?? 0;
        const config = CONFIG_NIVEL[nivel];
        return (
          <div key={nivel} className="flex items-center gap-3">
            <span className="text-xs font-medium w-14 text-[var(--texto-suave)] capitalize">
              {nivel}
            </span>
            <div className="flex-1 h-2.5 rounded-full bg-[var(--linea)] overflow-hidden">
              <div
                className="h-full rounded-full transition-all duration-700 ease-out"
                style={{ width: `${valor * 100}%`, background: config.color }}
              />
            </div>
            <span className="text-xs font-semibold w-10 text-right" style={{ color: config.color }}>
              {Math.round(valor * 100)}%
            </span>
          </div>
        );
      })}
    </div>
  );
}

export default IndicadorNivelRiesgo;
