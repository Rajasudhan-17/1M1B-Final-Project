import React, { useEffect, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { ShieldAlert } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../api/client";
import { ErrorBanner, QuantumLoader, SectionHeader, StatCard } from "../components/QuantumPrimitives";
import type { NoiseResponse } from "../types/quantum";

export const NoiseLabPage: React.FC = () => {
  const [twoQubitErr, setTwoQubitErr] = useState(0.02);
  const [singleQubitErr, setSingleQubitErr] = useState(0.001);
  const [readoutErr, setReadoutErr] = useState(0.0);
  const [shots, setShots] = useState(1024);
  const [activeCircuit, setActiveCircuit] = useState<"grover" | "sudoku">("grover");
  const [data, setData] = useState<NoiseResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const reduced = useReducedMotion();

  const runNoise = async () => {
    setLoading(true);
    setError(null);
    try {
      setData(
        await api.runNoise({
          two_qubit_error: twoQubitErr,
          single_qubit_error: singleQubitErr,
          readout_error: readoutErr,
          shots,
          seed: 42,
        })
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Noise simulation failed");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void runNoise();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const current = data ? data[activeCircuit] : null;
  const distData = current
    ? Object.keys(current.ideal_probabilities)
        .sort()
        .map((state) => ({
          state,
          ideal: Number((current.ideal_probabilities[state] * 100).toFixed(2)),
          noisy: Number((current.noisy_probabilities[state] * 100).toFixed(2)),
        }))
    : [];

  const sweepData = data
    ? data.sweep.map((s) => ({
        errorPct: Number((s.two_qubit_error * 100).toFixed(2)),
        grover: Number((s.grover_valid_prob * 100).toFixed(2)),
        sudoku: Number((s.sudoku_valid_prob * 100).toFixed(2)),
      }))
    : [];

  return (
    <div>
      <SectionHeader
        badge="Section 7 · Qiskit Aer Noise Simulator"
        title="Noise laboratory"
        subtitle="Simulate two-qubit depolarizing noise around the 2% reference setting on transpiled Simple Grover (84 CX) and Mini-Sudoku (100 CX) circuits."
      />

      <div className="lab-card mb-6 p-5">
        <h2 className="font-display mb-4 text-lg font-bold text-[#10231F]">Configure Aer noise model</h2>
        <div className="grid gap-4 md:grid-cols-5">
          <div className="flex flex-col justify-between">
            <label htmlFor="noise-2q" className="block font-mono text-xs font-bold text-[#10231F]">
              2-Qubit CX Error ({(twoQubitErr * 100).toFixed(1)}%)
            </label>
            <input
              id="noise-2q"
              type="range"
              min={0}
              max={0.08}
              step={0.005}
              value={twoQubitErr}
              onChange={(e) => setTwoQubitErr(Number(e.target.value))}
              className="mt-3 min-h-[44px] w-full accent-[#B83A12]"
            />
          </div>
          <div className="flex flex-col justify-between">
            <label htmlFor="noise-1q" className="block font-mono text-xs font-bold text-[#10231F]">
              1-Qubit Gate Error ({(singleQubitErr * 100).toFixed(2)}%)
            </label>
            <input
              id="noise-1q"
              type="range"
              min={0}
              max={0.02}
              step={0.001}
              value={singleQubitErr}
              onChange={(e) => setSingleQubitErr(Number(e.target.value))}
              className="mt-3 min-h-[44px] w-full accent-[#2533C9]"
            />
          </div>
          <div className="flex flex-col justify-between">
            <label htmlFor="noise-ro" className="block font-mono text-xs font-bold text-[#10231F]">
              Readout Error ({(readoutErr * 100).toFixed(1)}%)
            </label>
            <input
              id="noise-ro"
              type="range"
              min={0}
              max={0.05}
              step={0.005}
              value={readoutErr}
              onChange={(e) => setReadoutErr(Number(e.target.value))}
              className="mt-3 min-h-[44px] w-full accent-[#10231F]"
            />
          </div>
          <div>
            <label htmlFor="noise-shots" className="block font-mono text-xs font-bold text-[#10231F]">
              Shots
            </label>
            <select
              id="noise-shots"
              value={shots}
              onChange={(e) => setShots(Number(e.target.value))}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            >
              {[512, 1024, 2048].map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>
          <div className="flex items-end">
            <button
              type="button"
              onClick={runNoise}
              disabled={loading}
              className="inline-flex min-h-[44px] w-full items-center justify-center gap-2 whitespace-nowrap rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-4 py-2 font-mono text-sm font-bold text-[#10231F] shadow-[3px_3px_0_#10231F] transition hover:-translate-y-0.5 disabled:cursor-wait disabled:bg-[#E6F1EB]"
            >
              <ShieldAlert className="h-4 w-4" /> Run Aer sim ▶
            </button>
          </div>
        </div>
      </div>

      {error && <ErrorBanner message={error} />}
      {loading && <QuantumLoader label="Transpiling circuits and running Qiskit Aer noisy simulation..." />}

      {data && current && !loading && (
        <div className="space-y-6">
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => setActiveCircuit("grover")}
              className={`min-h-[44px] rounded-[4px] border-2 border-[#10231F] px-4 py-2 font-mono text-xs font-bold transition ${
                activeCircuit === "grover"
                  ? "bg-[#C8F04A] text-[#10231F] shadow-[3px_3px_0_#10231F]"
                  : "bg-[#FBFDFC] text-[#10231F]"
              }`}
            >
              Simple Grover (n=4, r=3 · {data.grover.transpiled_cx_count} CX)
            </button>
            <button
              type="button"
              onClick={() => setActiveCircuit("sudoku")}
              className={`min-h-[44px] rounded-[4px] border-2 border-[#10231F] px-4 py-2 font-mono text-xs font-bold transition ${
                activeCircuit === "sudoku"
                  ? "bg-[#C8F04A] text-[#10231F] shadow-[3px_3px_0_#10231F]"
                  : "bg-[#FBFDFC] text-[#10231F]"
              }`}
            >
              Mini-Sudoku (9Q, r=2 · {data.sudoku.transpiled_cx_count} CX)
            </button>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              label="ideal valid probability"
              value={`${(current.ideal_target_probability * 100).toFixed(2)}%`}
              sublabel="StatevectorSampler baseline"
              accent="cyan"
            />
            <StatCard
              label="noisy valid probability"
              value={`${(current.noisy_target_probability * 100).toFixed(2)}%`}
              sublabel={`Drop: -${(current.probability_degradation * 100).toFixed(2)}% pts`}
              accent="rose"
            />
            <StatCard
              label="transpiled circuit"
              value={`${current.transpiled_cx_count} CX`}
              sublabel={`Depth ${current.transpiled_depth} · Noise applied: ${current.noise_applied ? "Yes" : "No"}`}
              accent="amber"
            />
            <StatCard
              label="total variation distance"
              value={current.tvd.toFixed(4)}
              sublabel="Divergence from ideal distribution"
              accent="indigo"
            />
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                Ideal vs. noisy state distribution
              </h3>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={distData}>
                    <CartesianGrid stroke="#CFE2D8" strokeDasharray="3 3" vertical={false} />
                    <XAxis
                      dataKey="state"
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontSize: 9.5, fontFamily: "Space Mono" }}
                      angle={-35}
                      textAnchor="end"
                      height={44}
                    />
                    <YAxis
                      domain={[0, 100]}
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontFamily: "Space Mono", fontSize: 11 }}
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
                    />
                    <Legend wrapperStyle={{ fontFamily: "Space Mono", fontSize: 11 }} />
                    <Bar dataKey="ideal" name="Ideal (%)" fill="#2533C9" isAnimationActive={!reduced} />
                    <Bar dataKey="noisy" name="Noisy Aer (%)" fill="#B83A12" isAnimationActive={!reduced} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                Solution probability vs. 2-qubit error
              </h3>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={sweepData}>
                    <CartesianGrid stroke="#CFE2D8" strokeDasharray="3 3" />
                    <XAxis
                      dataKey="errorPct"
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontFamily: "Space Mono", fontSize: 11 }}
                      unit="%"
                    />
                    <YAxis
                      domain={[0, 100]}
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontFamily: "Space Mono", fontSize: 11 }}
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
                    />
                    <Legend wrapperStyle={{ fontFamily: "Space Mono", fontSize: 11 }} />
                    <ReferenceLine
                      x={2}
                      stroke="#10231F"
                      strokeDasharray="4 4"
                      label={{ value: "2% Ref", fill: "#10231F", fontSize: 11, fontFamily: "Space Mono" }}
                    />
                    <Line type="monotone" dataKey="grover" name="Simple Grover (%)" stroke="#2533C9" strokeWidth={2.8} isAnimationActive={!reduced} />
                    <Line type="monotone" dataKey="sudoku" name="Mini-Sudoku (%)" stroke="#B83A12" strokeWidth={2.8} isAnimationActive={!reduced} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            <div className="lab-card p-4">
              <div className="mb-2 font-mono text-xs font-bold text-[#2533C9] uppercase">Top 5 Ideal States</div>
              <div className="flex flex-wrap gap-2 font-mono text-xs text-[#10231F]">
                {current.top_ideal_states.map(([s, p]) => (
                  <span key={s} className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] px-2.5 py-1">
                    |{s}⟩: <strong className="text-[#2533C9]">{(p * 100).toFixed(2)}%</strong>
                  </span>
                ))}
              </div>
            </div>
            <div className="lab-card p-4">
              <div className="mb-2 font-mono text-xs font-bold text-[#B83A12] uppercase">Top 5 Noisy States</div>
              <div className="flex flex-wrap gap-2 font-mono text-xs text-[#10231F]">
                {current.top_noisy_states.map(([s, p]) => (
                  <span key={s} className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] px-2.5 py-1">
                    |{s}⟩: <strong className="text-[#B83A12]">{(p * 100).toFixed(2)}%</strong>
                  </span>
                ))}
              </div>
            </div>
          </div>

          <div className="lab-card p-5 text-sm leading-relaxed text-[#10231F]">
            <strong className="font-mono text-[#B83A12]">WHY NOISE ERODES GROVER · </strong>
            {data.explanation}
          </div>
        </div>
      )}
    </div>
  );
};
