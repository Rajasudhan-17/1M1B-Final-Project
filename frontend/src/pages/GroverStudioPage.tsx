import React, { useEffect, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { Play, Sparkles, Target } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api/client";
import {
  CircuitViewerPanel,
  ErrorBanner,
  QuantumLoader,
  SectionHeader,
  StatCard,
} from "../components/QuantumPrimitives";
import type { GroverRunResponse } from "../types/quantum";

export const GroverStudioPage: React.FC = () => {
  const [numQubits, setNumQubits] = useState(4);
  const [targetInput, setTargetInput] = useState("1011");
  const [iterations, setIterations] = useState(3);
  const [shots, setShots] = useState(1024);
  const [result, setResult] = useState<GroverRunResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const reduced = useReducedMotion();

  const handleQubitChange = (n: number) => {
    setNumQubits(n);
    const defaultTarget = n === 4 ? "1011" : "0".repeat(n - 1) + "1";
    setTargetInput(defaultTarget);
    const rec = Math.max(1, Math.floor((Math.PI / 4) * Math.sqrt(1 << n)));
    setIterations(rec);
  };

  const execute = async () => {
    setLoading(true);
    setError(null);
    try {
      const targets = targetInput
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      const res = await api.runGrover({ num_qubits: numQubits, targets, iterations, shots, seed: 42 });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run Grover search");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void execute();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const chartData = result
    ? Object.entries(result.counts).map(([state, count]) => ({
        state,
        counts: count,
        probability: Number(((result.probabilities[state] ?? 0) * 100).toFixed(2)),
        isMarked: result.search_space.marked_states.includes(state),
      }))
    : [];

  return (
    <div>
      <SectionHeader
        badge="Module A–E · Grover Search Studio"
        title="Grover search studio"
        subtitle="Configure an n-qubit unstructured search space, validate target bitstrings, synthesize a phase oracle, and run Grover iterations live on Qiskit."
      />

      {/* Parameter Card */}
      <div className="lab-card mb-6 p-5">
        <h2 className="font-display mb-4 text-lg font-bold text-[#10231F]">Set up the run</h2>
        <div className="grid gap-4 md:grid-cols-5">
          <div>
            <label htmlFor="studio-qubits" className="block font-mono text-xs font-bold text-[#10231F]">
              Qubits
            </label>
            <select
              id="studio-qubits"
              value={numQubits}
              onChange={(e) => handleQubitChange(Number(e.target.value))}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            >
              {[2, 3, 4, 5, 6].map((n) => (
                <option key={n} value={n}>
                  {n} qubits (N = {1 << n})
                </option>
              ))}
            </select>
          </div>

          <div className="md:col-span-2">
            <label htmlFor="studio-target" className="block font-mono text-xs font-bold text-[#10231F]">
              Target bitstring(s)
            </label>
            <input
              id="studio-target"
              type="text"
              value={targetInput}
              onChange={(e) => setTargetInput(e.target.value)}
              placeholder={"e.g. " + "0".repeat(numQubits - 1) + "1"}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            />
          </div>

          <div>
            <label htmlFor="studio-iter" className="block font-mono text-xs font-bold text-[#10231F]">
              Iterations
            </label>
            <input
              id="studio-iter"
              type="number"
              min={0}
              max={16}
              value={iterations}
              onChange={(e) => setIterations(Number(e.target.value))}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            />
          </div>

          <div className="flex flex-col justify-between gap-2">
            <div>
              <label htmlFor="studio-shots" className="block font-mono text-xs font-bold text-[#10231F]">
                Shots
              </label>
              <select
                id="studio-shots"
                value={shots}
                onChange={(e) => setShots(Number(e.target.value))}
                className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
              >
                {[256, 512, 1024, 2048, 4096].map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t-2 border-[#10231F]/15 pt-4">
          <span className="font-mono text-xs text-[#2B423D]">
            Comma-separate multiple bitstrings to test multi-solution amplification.
          </span>
          <button
            type="button"
            onClick={execute}
            disabled={loading}
            className="inline-flex min-h-[44px] items-center justify-center gap-2 whitespace-nowrap rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-5 py-2 font-mono text-sm font-bold text-[#10231F] shadow-[3px_3px_0_#10231F] transition hover:-translate-y-0.5 disabled:cursor-wait disabled:bg-[#E6F1EB]"
          >
            <Play className="h-4 w-4 fill-current" /> Run search
          </button>
        </div>
      </div>

      {error && <ErrorBanner message={error} />}
      {loading && <QuantumLoader label="Synthesizing oracle + diffuser and running StatevectorSampler..." />}

      {result && !loading && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              label="states in search space"
              value={result.search_space.total_states}
              sublabel={`${result.search_space.num_marked} marked · ${result.search_space.unmarked_states.length} unmarked`}
              accent="indigo"
              icon={<Target className="h-4 w-4" />}
            />
            <StatCard
              label="optimal iterations (r*)"
              value={result.optimal.recommended_iterations}
              sublabel={`Theory peak: ${(result.optimal.expected_success_probability * 100).toFixed(2)}%`}
              accent="cyan"
              icon={<Sparkles className="h-4 w-4" />}
            />
            <StatCard
              label="measured target prob"
              value={`${(result.target_probability * 100).toFixed(2)}%`}
              sublabel={`Statevector: ${((result.statevector_target_probability ?? 0) * 100).toFixed(2)}%`}
              accent="rose"
            />
            <StatCard
              label="top measured state"
              value={`|${result.most_frequent_state}⟩`}
              sublabel={`${result.counts[result.most_frequent_state]} / ${result.shots} shots`}
              accent="amber"
            />
          </div>

          <div className="lab-card p-5">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <h3 className="font-display text-lg font-bold text-[#10231F]">
                Measurement probability distribution
              </h3>
              <div className="flex items-center gap-3 font-mono text-xs text-[#10231F]">
                <span className="inline-flex items-center gap-1.5">
                  <span className="inline-block h-3 w-3 border border-[#10231F] bg-[#B83A12]" />
                  Target ({result.search_space.marked_states.join(", ")})
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <span className="inline-block h-3 w-3 border border-[#10231F] bg-[#2533C9]" />
                  Unmarked
                </span>
              </div>
            </div>
            <div className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 18, right: 12, left: 0, bottom: 18 }}>
                  <CartesianGrid stroke="#CFE2D8" strokeDasharray="3 3" vertical={false} />
                  <XAxis
                    dataKey="state"
                    stroke="#10231F"
                    tick={{ fill: "#10231F", fontSize: 10, fontFamily: "Space Mono" }}
                    angle={chartData.length > 16 ? -40 : 0}
                    textAnchor={chartData.length > 16 ? "end" : "middle"}
                    height={chartData.length > 16 ? 48 : 28}
                  />
                  <YAxis
                    domain={[0, 105]}
                    stroke="#10231F"
                    tick={{ fill: "#10231F", fontSize: 11, fontFamily: "Space Mono" }}
                    unit="%"
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#FBFDFC",
                      border: "2px solid #10231F",
                      borderRadius: 4,
                      color: "#10231F",
                      fontFamily: "Space Mono",
                      fontSize: 12,
                    }}
                    formatter={(value: number, _name, props) => [
                      `${value}% (${props.payload.counts} shots)`,
                      props.payload.isMarked ? "Target State" : "Unmarked State",
                    ]}
                  />
                  <Bar
                    dataKey="probability"
                    isAnimationActive={!reduced}
                    animationDuration={550}
                    radius={[2, 2, 0, 0]}
                  >
                    {chartData.map((entry) => (
                      <Cell key={entry.state} fill={entry.isMarked ? "#B83A12" : "#2533C9"} />
                    ))}
                    {chartData.length <= 16 && (
                      <LabelList
                        dataKey="probability"
                        position="top"
                        formatter={(v: number) => (v >= 4 ? `${v.toFixed(1)}%` : "")}
                        style={{ fill: "#10231F", fontSize: 10, fontFamily: "Space Mono", fontWeight: 700 }}
                      />
                    )}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="lab-card p-5 text-sm leading-relaxed text-[#10231F]">
            <strong className="font-mono text-[#2533C9]">NOTE · </strong>
            {result.search_space.oracle_mode_explanation}
          </div>

          <CircuitViewerPanel circuit={result.circuit} />
        </div>
      )}
    </div>
  );
};
