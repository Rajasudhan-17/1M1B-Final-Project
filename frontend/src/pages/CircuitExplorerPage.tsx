import React, { useEffect, useState } from "react";
import { Cpu } from "lucide-react";
import { api } from "../api/client";
import { CircuitViewerPanel, ErrorBanner, QuantumLoader, SectionHeader } from "../components/QuantumPrimitives";
import type { CircuitPayload } from "../types/quantum";

export const CircuitExplorerPage: React.FC = () => {
  const [circuitType, setCircuitType] = useState<
    "grover" | "oracle" | "diffuser" | "sudoku_oracle" | "sudoku_solver"
  >("grover");
  const [numQubits, setNumQubits] = useState(4);
  const [target, setTarget] = useState("1011");
  const [iterations, setIterations] = useState(2);
  const [decompose, setDecompose] = useState(false);
  const [payload, setPayload] = useState<CircuitPayload | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadCircuit = async () => {
    setLoading(true);
    setError(null);
    try {
      setPayload(
        await api.inspectCircuit({
          circuit_type: circuitType,
          num_qubits: numQubits,
          target: target.trim(),
          iterations,
          decompose,
        })
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to inspect circuit");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadCircuit();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div>
      <SectionHeader
        badge="Section 9 · Real Generated Qiskit Circuits"
        title="Circuit explorer"
        subtitle="Inspect actual Qiskit-generated circuits for the Full Grover Search, Target Phase Oracle, Diffuser, 9-Qubit Mini-Sudoku Oracle, and Complete Mini-Sudoku Solver."
      />

      <div className="lab-card mb-6 p-5">
        <h2 className="font-display mb-4 text-lg font-bold text-[#10231F]">Select circuit</h2>
        <div className="grid items-end gap-4 md:grid-cols-5">
          <div>
            <label htmlFor="circ-type" className="block font-mono text-xs font-bold text-[#10231F]">
              Circuit
            </label>
            <select
              id="circ-type"
              value={circuitType}
              onChange={(e) => setCircuitType(e.target.value as typeof circuitType)}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            >
              <option value="grover">Full Grover Circuit</option>
              <option value="oracle">Target Phase Oracle</option>
              <option value="diffuser">Grover Diffuser</option>
              <option value="sudoku_oracle">Mini-Sudoku Oracle (9Q)</option>
              <option value="sudoku_solver">Full Mini-Sudoku Solver</option>
            </select>
          </div>

          <div>
            <label htmlFor="circ-target" className="block font-mono text-xs font-bold text-[#10231F]">
              Target (Oracle/Grover)
            </label>
            <input
              id="circ-target"
              value={target}
              onChange={(e) => {
                setTarget(e.target.value);
                if (e.target.value.trim().length >= 2) setNumQubits(e.target.value.trim().length);
              }}
              disabled={circuitType === "diffuser" || circuitType.startsWith("sudoku")}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F] disabled:bg-[#E6F1EB] disabled:opacity-60"
            />
          </div>

          <div>
            <label htmlFor="circ-qubits" className="block font-mono text-xs font-bold text-[#10231F]">
              Qubits (Diffuser)
            </label>
            <select
              id="circ-qubits"
              value={numQubits}
              onChange={(e) => setNumQubits(Number(e.target.value))}
              disabled={circuitType !== "diffuser"}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F] disabled:bg-[#E6F1EB] disabled:opacity-60"
            >
              {[2, 3, 4, 5].map((n) => (
                <option key={n} value={n}>
                  {n} qubits
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="circ-iter" className="block font-mono text-xs font-bold text-[#10231F]">
              Iterations
            </label>
            <input
              id="circ-iter"
              type="number"
              min={1}
              max={5}
              value={iterations}
              onChange={(e) => setIterations(Number(e.target.value))}
              disabled={circuitType === "oracle" || circuitType === "diffuser" || circuitType === "sudoku_oracle"}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F] disabled:bg-[#E6F1EB] disabled:opacity-60"
            />
          </div>

          <div className="flex flex-col justify-between gap-2">
            <label className="inline-flex min-h-[24px] cursor-pointer items-center gap-2 font-mono text-xs font-bold text-[#10231F]">
              <input
                type="checkbox"
                checked={decompose}
                onChange={(e) => setDecompose(e.target.checked)}
                className="h-4 w-4 accent-[#2533C9]"
              />
              Decompose 1 level
            </label>
            <button
              type="button"
              onClick={loadCircuit}
              disabled={loading}
              className="inline-flex min-h-[44px] w-full items-center justify-center gap-2 rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-4 py-2 font-mono text-sm font-bold text-[#10231F] shadow-[3px_3px_0_#10231F] transition hover:-translate-y-0.5"
            >
              <Cpu className="h-4 w-4" /> Render ▶
            </button>
          </div>
        </div>
      </div>

      {error && <ErrorBanner message={error} />}
      {loading && <QuantumLoader label="Rendering Qiskit Matplotlib & Unicode circuit..." />}
      {payload && !loading && <CircuitViewerPanel circuit={payload} />}
    </div>
  );
};
