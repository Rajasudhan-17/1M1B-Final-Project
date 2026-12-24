import React, { useEffect, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { RefreshCw } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api/client";
import {
  CircuitViewerPanel,
  ErrorBanner,
  QuantumLoader,
  SectionHeader,
  StatCard,
} from "../components/QuantumPrimitives";
import type { DiffuserInspectResponse } from "../types/quantum";

export const DiffuserExplorerPage: React.FC = () => {
  const [numQubits, setNumQubits] = useState(4);
  const [sampleTarget, setSampleTarget] = useState("1011");
  const [data, setData] = useState<DiffuserInspectResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const reduced = useReducedMotion();

  const inspect = async (n = numQubits, t = sampleTarget) => {
    setLoading(true);
    setError(null);
    try {
      setData(await api.inspectDiffuser({ num_qubits: n, sample_target: t }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Diffuser verification failed");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void inspect();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const beforeData = data
    ? Object.entries(data.amplitudes_before).map(([state, amp]) => ({
        state,
        amplitude: Number(amp.toFixed(4)),
        isTarget: state === data.sample_target,
      }))
    : [];

  const afterData = data
    ? Object.entries(data.amplitudes_after).map(([state, amp]) => ({
        state,
        amplitude: Number(amp.toFixed(4)),
        isTarget: state === data.sample_target,
      }))
    : [];

  return (
    <div>
      <SectionHeader
        badge="Module C · Inversion About the Mean"
        title="Diffuser explorer"
        subtitle="Verify D = 2|s⟩⟨s| − I mathematically against its exact unitary matrix and observe amplitudes reflect across their mean μ."
      />

      <div className="lab-card mb-6 p-5">
        <h2 className="font-display mb-4 text-lg font-bold text-[#10231F]">Set up diffuser check</h2>
        <div className="flex flex-wrap items-end gap-4">
          <div>
            <label htmlFor="diff-qubits" className="block font-mono text-xs font-bold text-[#10231F]">
              Register size
            </label>
            <select
              id="diff-qubits"
              value={numQubits}
              onChange={(e) => {
                const n = Number(e.target.value);
                const t = n === 4 ? "1011" : "0".repeat(n - 1) + "1";
                setNumQubits(n);
                setSampleTarget(t);
              }}
              className="mt-1.5 block min-h-[44px] rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            >
              {[2, 3, 4, 5].map((n) => (
                <option key={n} value={n}>
                  {n} qubits ({1 << n} states)
                </option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="diff-target" className="block font-mono text-xs font-bold text-[#10231F]">
              Marked sample state
            </label>
            <input
              id="diff-target"
              value={sampleTarget}
              onChange={(e) => setSampleTarget(e.target.value)}
              className="mt-1.5 block min-h-[44px] rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            />
          </div>
          <button
            type="button"
            onClick={() => inspect()}
            disabled={loading}
            className="inline-flex min-h-[44px] items-center gap-2 rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-5 py-2 font-mono text-sm font-bold text-[#10231F] shadow-[3px_3px_0_#10231F] transition hover:-translate-y-0.5"
          >
            <RefreshCw className="h-4 w-4" /> Verify diffuser ▶
          </button>
        </div>
      </div>

      {error && <ErrorBanner message={error} />}
      {loading && <QuantumLoader label="Checking unitary matrix D = 2|s⟩⟨s| − I and Statevector inversion..." />}

      {data && !loading && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              label="unitary matrix check"
              value={data.unitary_matches_exact ? "EXACT MATCH" : "MISMATCH"}
              sublabel="Operator(D) == 2|s⟩⟨s| − I"
              accent="amber"
            />
            <StatCard
              label="mean amplitude (μ)"
              value={data.mean_amplitude_before_diffusion.toFixed(4)}
              sublabel="Reflection pivot before diffuser"
              accent="cyan"
            />
            <StatCard
              label="target amplitude jump"
              value={`${data.target_amplitude_before.toFixed(3)} → +${data.target_amplitude_after.toFixed(3)}`}
              sublabel={`After 1 step: P = ${(data.target_probability_after * 100).toFixed(2)}%`}
              accent="rose"
            />
            <StatCard
              label="diffuser complexity"
              value={`Depth ${data.circuit.metrics.depth}`}
              sublabel={`${data.circuit.metrics.gate_count} gates · ${data.circuit.metrics.transpiled_cx_count ?? 0} transpiled CX`}
              accent="indigo"
            />
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                Before diffusion (post-oracle amplitudes)
              </h3>
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={beforeData}>
                    <CartesianGrid stroke="#CFE2D8" strokeDasharray="3 3" vertical={false} />
                    <XAxis
                      dataKey="state"
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontSize: 10, fontFamily: "Space Mono" }}
                      angle={-35}
                      textAnchor="end"
                      height={44}
                    />
                    <YAxis
                      domain={[-1, 1]}
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontSize: 11, fontFamily: "Space Mono" }}
                    />
                    <ReferenceLine y={0} stroke="#10231F" />
                    <ReferenceLine y={data.mean_amplitude_before_diffusion} stroke="#B83A12" strokeDasharray="4 4" />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#FBFDFC",
                        border: "2px solid #10231F",
                        borderRadius: 4,
                        color: "#10231F",
                        fontFamily: "Space Mono",
                        fontSize: 12,
                      }}
                    />
                    <Bar dataKey="amplitude" isAnimationActive={!reduced} animationDuration={450} radius={[2, 2, 0, 0]}>
                      {beforeData.map((e) => (
                        <Cell key={e.state} fill={e.isTarget ? "#B83A12" : "#2533C9"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                After diffusion (2μ − α reflection)
              </h3>
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={afterData}>
                    <CartesianGrid stroke="#CFE2D8" strokeDasharray="3 3" vertical={false} />
                    <XAxis
                      dataKey="state"
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontSize: 10, fontFamily: "Space Mono" }}
                      angle={-35}
                      textAnchor="end"
                      height={44}
                    />
                    <YAxis
                      domain={[-1, 1]}
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontSize: 11, fontFamily: "Space Mono" }}
                    />
                    <ReferenceLine y={0} stroke="#10231F" />
                    <ReferenceLine y={data.mean_amplitude_before_diffusion} stroke="#B83A12" strokeDasharray="4 4" />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#FBFDFC",
                        border: "2px solid #10231F",
                        borderRadius: 4,
                        color: "#10231F",
                        fontFamily: "Space Mono",
                        fontSize: 12,
                      }}
                    />
                    <Bar dataKey="amplitude" isAnimationActive={!reduced} animationDuration={450} radius={[2, 2, 0, 0]}>
                      {afterData.map((e) => (
                        <Cell key={e.state} fill={e.isTarget ? "#B83A12" : "#2533C9"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="lab-card p-5 text-sm leading-relaxed text-[#10231F]">
            <strong className="font-mono text-[#2533C9]">INVERSION ABOUT THE MEAN · </strong>
            {data.explanation}
          </div>

          <CircuitViewerPanel circuit={data.circuit} />
        </div>
      )}
    </div>
  );
};
