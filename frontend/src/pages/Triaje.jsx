import { useState } from "react";
import { Loader2, HeartPulse, Wind, Gauge, Droplets, Sparkles, RotateCcw } from "lucide-react";
import Layout from "../components/Layout";
import IndicadorNivelRiesgo, { BarraProbabilidades } from "../components/IndicadorRiesgo";
import FactoresExplicativos from "../components/FactoresExplicativos";
import { predecirTriaje, crearPaciente, registrarTriaje } from "../api/endpoints";

const MOTIVOS_CONSULTA = [
  { valor: "dolor_toracico", etiqueta: "Dolor torácico" },
  { valor: "dificultad_respiratoria", etiqueta: "Dificultad respiratoria" },
  { valor: "trauma_leve", etiqueta: "Trauma leve" },
  { valor: "fiebre", etiqueta: "Fiebre" },
  { valor: "dolor_abdominal", etiqueta: "Dolor abdominal" },
  { valor: "cefalea", etiqueta: "Cefalea" },
  { valor: "herida_cortante", etiqueta: "Herida cortante" },
  { valor: "mareo_sincope", etiqueta: "Mareo / síncope" },
  { valor: "dolor_lumbar", etiqueta: "Dolor lumbar" },
  { valor: "vomitos_diarrea", etiqueta: "Vómitos / diarrea" },
  { valor: "reaccion_alergica", etiqueta: "Reacción alérgica" },
  { valor: "control_rutinario", etiqueta: "Control rutinario" },
];

const ESTADO_INICIAL = {
  edad: "",
  motivo_consulta: "dolor_toracico",
  frecuencia_cardiaca: "",
  frecuencia_respiratoria: "",
  presion_arterial_sistolica: "",
  saturacion_oxigeno: "",
  hipertension: false,
  diabetes: false,
  modelo: "RandomForest",
};

export default function Triaje() {
  const [form, setForm] = useState(ESTADO_INICIAL);
  const [resultado, setResultado] = useState(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState("");
  const [guardando, setGuardando] = useState(false);
  const [guardado, setGuardado] = useState(false);
  const [horaLlegada] = useState(() => new Date());

  const onChange = (campo, valor) => {
    setForm((f) => ({ ...f, [campo]: valor }));
    setResultado(null);
    setGuardado(false);
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setCargando(true);
    setResultado(null);
    try {
      const payload = {
        ...form,
        edad: Number(form.edad),
        frecuencia_cardiaca: Number(form.frecuencia_cardiaca),
        frecuencia_respiratoria: Number(form.frecuencia_respiratoria),
        presion_arterial_sistolica: Number(form.presion_arterial_sistolica),
        saturacion_oxigeno: Number(form.saturacion_oxigeno),
      };
      const data = await predecirTriaje(payload);
      setResultado(data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "No se pudo obtener la predicción. Verifica que el backend esté disponible."
      );
    } finally {
      setCargando(false);
    }
  };

  const onGuardarTriaje = async (nivelDecidido) => {
    setGuardando(true);
    try {
      const paciente = await crearPaciente(Number(form.edad));
      await registrarTriaje({
        paciente_id: paciente.id,
        fase: "post",
        motivo_consulta: form.motivo_consulta,
        frecuencia_cardiaca: Number(form.frecuencia_cardiaca),
        frecuencia_respiratoria: Number(form.frecuencia_respiratoria),
        presion_arterial_sistolica: Number(form.presion_arterial_sistolica),
        saturacion_oxigeno: Number(form.saturacion_oxigeno),
        hipertension: form.hipertension,
        diabetes: form.diabetes,
        modelo_usado: resultado.modelo_usado,
        nivel_sugerido: resultado.nivel_sugerido,
        confianza_modelo: resultado.confianza,
        nivel_decidido: nivelDecidido,
        hora_llegada: horaLlegada.toISOString(),
        hora_clasificacion: new Date().toISOString(),
      });
      setGuardado(true);
    } catch (err) {
      setError("No se pudo guardar el registro de triaje.");
    } finally {
      setGuardando(false);
    }
  };

  const onNuevoTriaje = () => {
    setForm(ESTADO_INICIAL);
    setResultado(null);
    setGuardado(false);
    setError("");
  };

  return (
    <Layout>
      <div className="mb-7">
        <h1 className="font-display text-3xl font-semibold text-[var(--azul-noche)]">
          Evaluación de triaje
        </h1>
        <p className="text-[var(--texto-suave)] text-sm mt-1">
          Ingresa los datos clínicos del paciente para obtener una sugerencia de priorización.
        </p>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Formulario */}
        <form
          onSubmit={onSubmit}
          className="bg-white rounded-2xl border border-[var(--linea)] p-6 space-y-5 h-fit"
        >
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-medium text-[var(--texto-suave)] mb-1.5 block">
                Edad
              </label>
              <input
                type="number" min="18" max="120" required
                value={form.edad}
                onChange={(e) => onChange("edad", e.target.value)}
                placeholder="años"
                className="w-full px-3 py-2.5 rounded-lg border border-[var(--linea)] text-sm focus:border-[var(--acento)]"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-[var(--texto-suave)] mb-1.5 block">
                Motivo de consulta
              </label>
              <select
                value={form.motivo_consulta}
                onChange={(e) => onChange("motivo_consulta", e.target.value)}
                className="w-full px-3 py-2.5 rounded-lg border border-[var(--linea)] text-sm focus:border-[var(--acento)] bg-white"
              >
                {MOTIVOS_CONSULTA.map((m) => (
                  <option key={m.valor} value={m.valor}>{m.etiqueta}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="border-t border-[var(--linea)] pt-5">
            <p className="text-xs font-semibold text-[var(--azul-noche)] mb-3 uppercase tracking-wide">
              Signos vitales
            </p>
            <div className="grid grid-cols-2 gap-4">
              <CampoVital
                icono={HeartPulse}
                label="Frec. cardíaca"
                sufijo="lpm"
                value={form.frecuencia_cardiaca}
                onChange={(v) => onChange("frecuencia_cardiaca", v)}
              />
              <CampoVital
                icono={Wind}
                label="Frec. respiratoria"
                sufijo="rpm"
                value={form.frecuencia_respiratoria}
                onChange={(v) => onChange("frecuencia_respiratoria", v)}
              />
              <CampoVital
                icono={Gauge}
                label="Presión sistólica"
                sufijo="mmHg"
                value={form.presion_arterial_sistolica}
                onChange={(v) => onChange("presion_arterial_sistolica", v)}
              />
              <CampoVital
                icono={Droplets}
                label="Saturación O₂"
                sufijo="%"
                value={form.saturacion_oxigeno}
                onChange={(v) => onChange("saturacion_oxigeno", v)}
              />
            </div>
          </div>

          <div className="border-t border-[var(--linea)] pt-5">
            <p className="text-xs font-semibold text-[var(--azul-noche)] mb-3 uppercase tracking-wide">
              Comorbilidades
            </p>
            <div className="flex gap-4">
              <Checkbox
                label="Hipertensión"
                checked={form.hipertension}
                onChange={(v) => onChange("hipertension", v)}
              />
              <Checkbox
                label="Diabetes"
                checked={form.diabetes}
                onChange={(v) => onChange("diabetes", v)}
              />
            </div>
          </div>

          <div className="border-t border-[var(--linea)] pt-5">
            <label className="text-xs font-medium text-[var(--texto-suave)] mb-1.5 block">
              Modelo de predicción
            </label>
            <div className="flex gap-2">
              {["RandomForest", "XGBoost"].map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => onChange("modelo", m)}
                  className={`flex-1 py-2 rounded-lg text-sm font-medium border transition-colors ${
                    form.modelo === m
                      ? "bg-[var(--acento)] text-white border-[var(--acento)]"
                      : "border-[var(--linea)] text-[var(--texto-suave)] hover:border-[var(--acento)]"
                  }`}
                >
                  {m === "RandomForest" ? "Random Forest" : "XGBoost"}
                </button>
              ))}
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
            className="w-full bg-[var(--azul-noche)] hover:bg-[var(--azul-noche-soft)] text-white font-medium text-sm py-3 rounded-lg transition-colors flex items-center justify-center gap-2 disabled:opacity-60"
          >
            {cargando ? <Loader2 size={16} className="animate-spin" /> : <Sparkles size={16} />}
            {cargando ? "Analizando..." : "Obtener sugerencia de triaje"}
          </button>
        </form>

        {/* Resultado */}
        <div className="space-y-5">
          {!resultado && !cargando && (
            <div className="bg-white rounded-2xl border border-dashed border-[var(--linea)] p-10 text-center h-full flex flex-col items-center justify-center">
              <Sparkles size={28} className="text-[var(--linea)] mb-3" />
              <p className="text-sm text-[var(--texto-suave)] max-w-xs">
                Completa el formulario y presiona "Obtener sugerencia" para ver
                el nivel de riesgo estimado y los factores que lo explican.
              </p>
            </div>
          )}

          {cargando && (
            <div className="bg-white rounded-2xl border border-[var(--linea)] p-10 text-center h-full flex flex-col items-center justify-center">
              <Loader2 size={28} className="text-[var(--acento)] animate-spin mb-3" />
              <p className="text-sm text-[var(--texto-suave)]">Calculando nivel de riesgo...</p>
            </div>
          )}

          {resultado && !cargando && (
            <>
              <IndicadorNivelRiesgo nivel={resultado.nivel_sugerido} confianza={resultado.confianza} />

              <div className="bg-white rounded-xl border border-[var(--linea)] p-5">
                <p className="text-xs font-semibold text-[var(--azul-noche)] mb-3 uppercase tracking-wide">
                  Distribución de probabilidad
                </p>
                <BarraProbabilidades probabilidades={resultado.probabilidades} />
              </div>

              <FactoresExplicativos factores={resultado.factores_explicativos} />

              {!guardado ? (
                <div className="bg-white rounded-xl border border-[var(--linea)] p-5">
                  <p className="text-sm font-medium text-[var(--azul-noche)] mb-3">
                    ¿Confirmas el nivel de triaje a registrar?
                  </p>
                  <div className="grid grid-cols-3 gap-2">
                    {["bajo", "medio", "alto"].map((nivel) => (
                      <button
                        key={nivel}
                        onClick={() => onGuardarTriaje(nivel)}
                        disabled={guardando}
                        className={`py-2.5 rounded-lg text-sm font-medium capitalize border-2 transition-colors disabled:opacity-50 ${
                          nivel === resultado.nivel_sugerido
                            ? "border-[var(--acento)] bg-[var(--acento)] text-white"
                            : "border-[var(--linea)] text-[var(--texto-suave)] hover:border-[var(--acento)]"
                        }`}
                      >
                        {nivel}
                      </button>
                    ))}
                  </div>
                  <p className="text-xs text-[var(--texto-suave)] mt-2.5">
                    Selecciona el nivel que decidas aplicar; puede coincidir o no con la sugerencia.
                  </p>
                </div>
              ) : (
                <div className="bg-[var(--riesgo-bajo-bg)] border border-[var(--riesgo-bajo)]/30 rounded-xl p-5 flex items-center justify-between">
                  <p className="text-sm font-medium text-[var(--riesgo-bajo)]">
                    ✓ Triaje registrado correctamente
                  </p>
                  <button
                    onClick={onNuevoTriaje}
                    className="flex items-center gap-1.5 text-sm font-medium text-[var(--acento)] hover:underline"
                  >
                    <RotateCcw size={14} />
                    Nuevo triaje
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </Layout>
  );
}

function CampoVital({ icono: Icon, label, sufijo, value, onChange }) {
  return (
    <div>
      <label className="text-xs font-medium text-[var(--texto-suave)] mb-1.5 flex items-center gap-1.5">
        <Icon size={13} />
        {label}
      </label>
      <div className="relative">
        <input
          type="number" step="0.1" required
          value={value}
          onChange={(e) => onChange(e.target.value)}
          className="w-full px-3 py-2.5 rounded-lg border border-[var(--linea)] text-sm focus:border-[var(--acento)]"
        />
        <span className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-[var(--texto-suave)]">
          {sufijo}
        </span>
      </div>
    </div>
  );
}

function Checkbox({ label, checked, onChange }) {
  return (
    <label className="flex items-center gap-2 cursor-pointer select-none">
      <input
        type="checkbox"
        checked={checked}
        onChange={(e) => onChange(e.target.checked)}
        className="w-4 h-4 rounded accent-[var(--acento)]"
      />
      <span className="text-sm text-[var(--texto)]">{label}</span>
    </label>
  );
}
