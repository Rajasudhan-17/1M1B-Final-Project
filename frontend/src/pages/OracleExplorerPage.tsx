import React, { useEffect, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { Search } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api/client";
import {
  CircuitViewerPanel,
  ErrorBanner,
  QuantumLoader,
  SectionHeader,
  StatCard,
} from "../components/QuantumPrimitives";
import type { OracleInspectResponse } from "../types/quantum";

export const OracleExplorerPage: React.FC = () => {
  const [mode, setMode] = useState<"target" | "sudoku">("target");
  const [target, setTarget] = useState("1011");
  const [data, setData] = useState<OracleInspectResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const reduced = useReducedMotion();

  const inspect = async (overrideMode?: "target" | "sudoku") => {
    const activeMode = overrideMode ?? mode;
    setLoading(true);
    setError(null);
    try {
      const targets = target
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      setData(await api.inspectOracle({ mode: activeMode, targets }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Oracle inspection failed");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void inspect();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const ampData = data
    ? Object.entries(data.amplitudes).map(([state, amp]) => ({
        state,
        amplitude: Number(amp.toFixed(4)),
        prob: Number(((data.probabilities[state] ?? 0) * 100).toFixed(2)),
        isMarked: data.targets.includes(state),
      }))
    : [];

  return (
    <div>
      <SectionHeader
        badge="Module B & Section 5 · Phase Marking"
        title="Oracle explorer"
        subtitle="Inspect how phase oracles negate marked states without changing immediate measurement probabilities, and verify Mini-Sudoku ancilla uncomputation."
      />

      <div className="lab-card mb-6 p-5">
        <h2 className="font-display mb-4 text-lg font-bold text-[#10231F]">Set up oracle inspection</h2>
        <div className="flex flex-wrap items-end gap-4">
          <div>
            <span className="block font-mono text-xs font-bold text-[#10231F]">Oracle type</span>
            <div className="mt-1.5 flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => {
                  setMode("target");
                  void inspect("target");
                }}
                className={`min-h-[44px] rounded-[4px] border-2 border-[#10231F] px-3.5 py-2 font-mono text-xs font-bold ${
                  mode === "target" ? "bg-[#C8F04A] text-[#10231F]" : "bg-[#FBFDFC] text-[#10231F]"
                }`}
              >
                Target Phase Oracle
              </button>
              <button
                type="button"
                onClick={() => {
                  setMode("sudoku");
                  void inspect("sudoku");
                }}
                className={`min-h-[44px] rounded-[4px] border-2 border-[#10231F] px-3.5 py-2 font-mono text-xs font-bold ${
                  mode === "sudoku" ? "bg-[#C8F04A] text-[#10231F]" : "bg-[#FBFDFC] text-[#10231F]"
                }`}
              >
                Mini-Sudoku Oracle (9Q)
              </button>
            </div>
          </div>

          {mode === "target" && (
            <div className="min-w-[220px] flex-1">
              <label htmlFor="oracle-target" className="block font-mono text-xs font-bold text-[#10231F]">
                Target bitstring(s)
              </label>
              <input
                id="oracle-target"
                value={target}
                onChange={(e) => setTarget(e.target.value)}
                className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
              />
            </div>
          )}

          <button
            type="button"
            onClick={() => inspect()}
            disabled={loading}
            className="inline-flex min-h-[44px] items-center gap-2 rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-5 py-2 font-mono text-sm font-bold text-[#10231F] shadow-[3px_3px_0_#10231F] transition hover:-translate-y-0.5"
          >
            <Search className="h-4 w-4" /> Verify oracle ▶
          </button>
        </div>
      </div>

      {error && <ErrorBanner message={error} />}
      {loading && <QuantumLoader label="Verifying Statevector phase inversions..." />}

      {data && !loading && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-3">
            <StatCard
              label="marked state(s) (−1 phase)"
              value={data.targets.join(", ")}
              sublabel="Phase inverted relative to unmarked states"
              accent="rose"
            />
            <StatCard
              label="oracle verification"
              value={data.is_valid ? "PASSED" : "FAILED"}
              sublabel={
                data.mode === "sudoku"
                  ? `Ancillas |0⟩: ${((data.ancilla_zero_probability ?? 0) * 100).toFixed(4)}%`
                  : "Unmarked states remain +1/√N"
              }
              accent="amber"
            />
            <StatCard
              label="post-oracle measurement"
              value={data.probabilities_remain_uniform ? "Uniform 1/N" : "Non-uniform"}
              sublabel="Phase flip alone does not alter |α|²"
              accent="cyan"
            />
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                Signed amplitudes after oracle
              </h3>
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={ampData}>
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
                      domain={[-0.6, 0.6]}
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontSize: 11, fontFamily: "Space Mono" }}
                    />
                    <ReferenceLine y={0} stroke="#10231F" />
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
                      {ampData.map((entry) => (
                        <Cell key={entry.state} fill={entry.isMarked ? "#B83A12" : "#2533C9"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                Measurement probability right after oracle
              </h3>
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={ampData}>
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
                      domain={[0, 30]}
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
                    />
                    <Bar dataKey="prob" isAnimationActive={!reduced} animationDuration={450} fill="#2533C9" radius={[2, 2, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="lab-card p-5 text-sm leading-relaxed text-[#10231F]">
            <strong className="font-mono text-[#B83A12]">PHASE KICKBACK · </strong>
            {data.explanation}
          </div>

          <CircuitViewerPanel circuit={data.circuit} />
        </div>
      )}
    </div>
  );
};
