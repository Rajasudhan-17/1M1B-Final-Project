import React, { useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { AlertTriangle, Cpu, Image as ImageIcon, Layers, Terminal } from "lucide-react";
import type { CircuitPayload } from "../types/quantum";

const ACCENT_MARKER = {
  cyan: "bg-[#2533C9]",
  violet: "bg-[#2533C9]",
  indigo: "bg-[#10231F]",
  amber: "bg-[#C8F04A]",
  rose: "bg-[#B83A12]",
};

export const StatCard: React.FC<{
  label: string;
  value: string | number;
  sublabel?: string;
  accent?: keyof typeof ACCENT_MARKER;
  icon?: React.ReactNode;
  delay?: number;
}> = ({ label, value, sublabel, accent = "cyan", icon, delay = 0 }) => {
  const reduced = useReducedMotion();
  return (
    <motion.div
      initial={reduced ? false : { opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={reduced ? { duration: 0 } : { duration: 0.28, delay, ease: "easeOut" }}
      whileHover={reduced ? undefined : { y: -2 }}
      className="lab-card p-5"
    >
      <div className="flex items-start justify-between gap-2">
        <div className="font-mono text-3xl font-bold tracking-tight text-[#10231F]">{value}</div>
        <div className="flex items-center gap-2">
          {icon && <span className="text-[#10231F]">{icon}</span>}
          <span
            aria-hidden="true"
            className={`inline-block h-2.5 w-2.5 rounded-[2px] border border-[#10231F] ${ACCENT_MARKER[accent]}`}
          />
        </div>
      </div>
      <div className="mt-1.5 text-sm font-semibold text-[#10231F]">{label}</div>
      {sublabel && <div className="mt-1 font-mono text-xs text-[#2B423D]">{sublabel}</div>}
    </motion.div>
  );
};

export const SectionHeader: React.FC<{
  badge: string;
  title: string;
  subtitle: string;
  actions?: React.ReactNode;
}> = ({ badge, title, subtitle, actions }) => {
  const reduced = useReducedMotion();
  return (
    <motion.div
      initial={reduced ? false : { opacity: 0, y: -6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={reduced ? { duration: 0 } : { duration: 0.24 }}
      className="mb-6 flex flex-wrap items-end justify-between gap-4"
    >
      <div>
        <span className="inline-flex items-center gap-2 rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-2.5 py-1 font-mono text-[11px] font-bold tracking-wider text-[#10231F] uppercase">
          {badge}
        </span>
        <h1 className="font-display mt-3 text-3xl font-extrabold tracking-tight text-[#10231F] sm:text-4xl">
          {title}
        </h1>
        <p className="mt-1.5 max-w-3xl text-base text-[#1F3530]">{subtitle}</p>
      </div>
      {actions && <div className="flex items-center gap-2">{actions}</div>}
    </motion.div>
  );
};

export const QuantumLoader: React.FC<{ label?: string }> = ({
  label = "Running Qiskit simulation...",
}) => {
  const reduced = useReducedMotion();
  return (
    <div role="status" aria-live="polite" className="lab-card flex flex-col items-center justify-center p-10 text-center">
      <div className="flex h-10 items-end gap-2">
        {[0, 1, 2, 3, 4].map((i) => (
          <motion.span
            key={i}
            className="w-2.5 rounded-[2px] border border-[#10231F] bg-[#2533C9]"
            animate={reduced ? { height: "24px" } : { height: ["12px", "36px", "12px"] }}
            transition={
              reduced
                ? { duration: 0 }
                : { duration: 0.9, repeat: Infinity, delay: i * 0.12, ease: "easeInOut" }
            }
          />
        ))}
      </div>
      <p className="mt-4 font-mono text-sm font-bold text-[#10231F]">{label}</p>
    </div>
  );
};

export const ErrorBanner: React.FC<{ message: string; onRetry?: () => void }> = ({ message, onRetry }) => (
  <div
    role="alert"
    className="mb-5 flex flex-wrap items-center justify-between gap-3 rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-4 py-3 text-sm text-[#10231F] shadow-[4px_4px_0_#B83A12]"
  >
    <div className="flex items-center gap-2.5">
      <span className="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-[4px] border border-[#10231F] bg-[#B83A12] text-[#FBFDFC]">
        <AlertTriangle className="h-4 w-4" />
      </span>
      <span className="font-medium">
        <strong className="font-mono text-[#B83A12]">ERROR: </strong>
        {message}
      </span>
    </div>
    {onRetry && (
      <button
        onClick={onRetry}
        className="lab-gate px-3 py-1.5 font-mono text-xs font-bold hover:bg-[#C8F04A]"
      >
        Retry
      </button>
    )}
  </div>
);

export const CircuitViewerPanel: React.FC<{
  circuit: CircuitPayload;
  title?: string;
}> = ({ circuit, title }) => {
  const [tab, setTab] = useState<"diagram" | "text" | "gates">("diagram");
  const m = circuit.metrics;

  return (
    <div className="lab-card p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="font-display text-lg font-bold text-[#10231F]">
            {title ?? `Quantum Circuit — ${circuit.name}`}
          </h3>
          <div className="mt-2 flex flex-wrap gap-2 font-mono text-xs">
            <span className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] px-2.5 py-0.5 text-[#10231F]">
              Qubits: <strong>{m.num_qubits}</strong>
            </span>
            <span className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] px-2.5 py-0.5 text-[#10231F]">
              Depth: <strong>{m.depth}</strong>
            </span>
            <span className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] px-2.5 py-0.5 text-[#10231F]">
              Gates: <strong>{m.gate_count}</strong>
            </span>
            {m.transpiled_depth !== undefined && (
              <span className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] px-2.5 py-0.5 text-[#2533C9]">
                Transpiled Depth: <strong>{m.transpiled_depth}</strong>
              </span>
            )}
            {m.transpiled_cx_count !== undefined && (
              <span className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] px-2.5 py-0.5 text-[#B83A12]">
                CX Gates: <strong>{m.transpiled_cx_count}</strong>
              </span>
            )}
          </div>
        </div>

        <div className="flex flex-wrap gap-1.5 font-mono text-xs">
          <button
            type="button"
            onClick={() => setTab("diagram")}
            className={`inline-flex min-h-[44px] items-center gap-1.5 rounded-[4px] border-2 border-[#10231F] px-3 py-2 font-bold transition ${
              tab === "diagram" ? "bg-[#C8F04A] text-[#10231F]" : "bg-[#FBFDFC] text-[#10231F] hover:bg-[#E6F1EB]"
            }`}
          >
            <ImageIcon className="h-3.5 w-3.5" /> Visual Circuit
          </button>
          <button
            type="button"
            onClick={() => setTab("text")}
            className={`inline-flex min-h-[44px] items-center gap-1.5 rounded-[4px] border-2 border-[#10231F] px-3 py-2 font-bold transition ${
              tab === "text" ? "bg-[#C8F04A] text-[#10231F]" : "bg-[#FBFDFC] text-[#10231F] hover:bg-[#E6F1EB]"
            }`}
          >
            <Terminal className="h-3.5 w-3.5" /> ASCII / Unicode
          </button>
          <button
            type="button"
            onClick={() => setTab("gates")}
            className={`inline-flex min-h-[44px] items-center gap-1.5 rounded-[4px] border-2 border-[#10231F] px-3 py-2 font-bold transition ${
              tab === "gates" ? "bg-[#C8F04A] text-[#10231F]" : "bg-[#FBFDFC] text-[#10231F] hover:bg-[#E6F1EB]"
            }`}
          >
            <Layers className="h-3.5 w-3.5" /> Operations ({circuit.total_gate_rows})
          </button>
        </div>
      </div>

      {tab === "diagram" && (
        <div className="overflow-x-auto rounded-[4px] border-2 border-[#10231F] bg-[#0F1424] p-3">
          <img
            src={circuit.image_data_url}
            alt={`Quantum circuit ${circuit.name}`}
            className="mx-auto max-h-[460px] w-auto"
          />
        </div>
      )}

      {tab === "text" && (
        <pre className="max-h-[420px] overflow-auto rounded-[4px] border-2 border-[#10231F] bg-[#10231F] p-4 font-mono text-xs leading-relaxed text-[#E6F1EB]">
          {circuit.text}
        </pre>
      )}

      {tab === "gates" && (
        <div className="grid gap-4 md:grid-cols-2">
          <div className="rounded-[4px] border-2 border-[#10231F] bg-[#E6F1EB]/60 p-3">
            <div className="mb-2 flex items-center gap-1.5 font-mono text-xs font-bold text-[#10231F] uppercase">
              <Cpu className="h-3.5 w-3.5 text-[#2533C9]" /> Operation Counts
            </div>
            <div className="flex flex-wrap gap-2">
              {Object.entries(m.operation_counts).map(([op, count]) => (
                <span
                  key={op}
                  className="rounded-[4px] border border-[#10231F] bg-[#FBFDFC] px-2.5 py-1 font-mono text-xs text-[#10231F]"
                >
                  {op}: <strong className="text-[#2533C9]">{count}</strong>
                </span>
              ))}
            </div>
          </div>
          <div className="max-h-56 overflow-auto rounded-[4px] border-2 border-[#10231F] bg-[#E6F1EB]/60 p-3">
            <div className="mb-2 font-mono text-xs font-bold text-[#10231F] uppercase">
              Gate Sequence (first {circuit.gates.length})
            </div>
            <div className="space-y-1 font-mono text-xs">
              {circuit.gates.map((g) => (
                <div key={g.index} className="flex justify-between border-b border-[#10231F]/15 py-0.5 text-[#10231F]">
                  <span className="font-bold text-[#2533C9]">
                    #{g.index + 1} {g.name}
                  </span>
                  <span>q[{g.qubits.join(", ")}]</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
