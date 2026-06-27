import { Lightbulb } from "lucide-react";

export default function FactoresExplicativos({ factores }) {
  if (!factores || factores.length === 0) return null;

  const maxScore = Math.max(...factores.map((f) => f.score), 0.0001);

  return (
    <div className="rounded-xl border border-[var(--linea)] bg-white p-5">
      <div className="flex items-center gap-2 mb-4">
        <Lightbulb size={17} className="text-[var(--acento)]" />
        <h3 className="font-display text-base font-semibold text-[var(--azul-noche)]">
          Factores que más influyeron
        </h3>
      </div>
      <div className="space-y-3.5">
        {factores.map((factor, i) => (
          <div key={factor.variable}>
            <div className="flex items-baseline justify-between mb-1">
              <span className="text-sm text-[var(--texto)]">{factor.descripcion}</span>
              <span className="text-xs text-[var(--texto-suave)] font-medium ml-2 shrink-0">
                #{i + 1}
              </span>
            </div>
            <div className="h-1.5 rounded-full bg-[var(--papel)] overflow-hidden">
              <div
                className="h-full rounded-full bg-[var(--acento)]"
                style={{ width: `${(factor.score / maxScore) * 100}%` }}
              />
            </div>
          </div>
        ))}
      </div>
      <p className="text-xs text-[var(--texto-suave)] mt-4 pt-3 border-t border-[var(--linea)]">
        Esta es una sugerencia del sistema. La decisión final siempre corresponde
        al profesional de triaje a cargo.
      </p>
    </div>
  );
}
