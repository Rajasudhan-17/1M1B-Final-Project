import React, { useEffect, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { Check, ShieldCheck } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api/client";
import {
  CircuitViewerPanel,
  ErrorBanner,
  QuantumLoader,
  SectionHeader,
  StatCard,
} from "../components/QuantumPrimitives";
import { SudokuBoardCard } from "../components/SudokuBoardCard";
import type { SudokuResponse } from "../types/quantum";

export const SudokuLabPage: React.FC = () => {
  const [iterations, setIterations] = useState(2);
  const [shots, setShots] = useState(1024);
  const [showClassical, setShowClassical] = useState(true);
  const [data, setData] = useState<SudokuResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const reduced = useReducedMotion();

  const solve = async () => {
    setLoading(true);
    setError(null);
    try {
      setData(await api.solveSudoku({ iterations, shots, seed: 42 }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run Mini-Sudoku solver");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void solve();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const histData = data
    ? [...data.board_table]
        .sort((a, b) => a.board.localeCompare(b.board))
        .map((row) => ({
          board: row.board,
          probability: Number((row.probability * 100).toFixed(2)),
          counts: row.counts,
          isValid: row.is_valid_classical,
        }))
    : [];

  return (
    <div>
      <SectionHeader
        badge="Section 5 · 9-Qubit Quantum Constraint Solver"
        title="Mini-Sudoku solver"
        subtitle="4 variable qubits (v0..v3), 4 XOR clause ancillas, and 1 output |−⟩ ancilla with full uncomputation—compared against an exhaustive classical checker."
      />

      {/* Parameter Card + Constraints */}
      <div className="mb-6 grid gap-6 lg:grid-cols-3">
        <div className="lab-card p-5 lg:col-span-2">
          <h2 className="font-display mb-4 text-lg font-bold text-[#10231F]">Set up the run</h2>
          <div className="grid items-end gap-4 sm:grid-cols-3">
            <div>
              <label htmlFor="sudoku-iter" className="block font-mono text-xs font-bold text-[#10231F]">
                Grover iterations
              </label>
              <select
                id="sudoku-iter"
                value={iterations}
                onChange={(e) => setIterations(Number(e.target.value))}
                className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
              >
                {[0, 1, 2, 3, 4].map((r) => (
                  <option key={r} value={r}>
                    r = {r} {r === 2 ? "(Optimal)" : r === 1 ? "(1-iter check)" : ""}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor="sudoku-shots" className="block font-mono text-xs font-bold text-[#10231F]">
                Shots
              </label>
              <select
                id="sudoku-shots"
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
            <div>
              <button
                type="button"
                onClick={solve}
                disabled={loading}
                className="inline-flex min-h-[44px] w-full items-center justify-center gap-2 whitespace-nowrap rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-4 py-2 font-mono text-sm font-bold text-[#10231F] shadow-[3px_3px_0_#10231F] transition hover:-translate-y-0.5 disabled:cursor-wait disabled:bg-[#E6F1EB]"
              >
                Solve Sudoku ▶
              </button>
            </div>
          </div>

          <label className="mt-4 inline-flex min-h-[44px] cursor-pointer items-center gap-2.5 text-sm font-medium text-[#10231F]">
            <input
              type="checkbox"
              checked={showClassical}
              onChange={(e) => setShowClassical(e.target.checked)}
              className="h-4 w-4 accent-[#2533C9]"
            />
            Show classical 16-board constraint checker alongside quantum solver
          </label>
        </div>

        <div className="lab-card p-5">
          <div className="mb-3 font-mono text-xs font-bold tracking-wider text-[#2533C9] uppercase">
            4 Binary XOR Constraints
          </div>
          <div className="grid grid-cols-2 gap-2.5 font-mono text-xs font-bold text-[#10231F]">
            <div className="rounded-[4px] border-2 border-[#10231F] bg-[#E6F1EB] px-3 py-2.5">c0: v0 ≠ v1</div>
            <div className="rounded-[4px] border-2 border-[#10231F] bg-[#E6F1EB] px-3 py-2.5">c1: v0 ≠ v2</div>
            <div className="rounded-[4px] border-2 border-[#10231F] bg-[#E6F1EB] px-3 py-2.5">c2: v1 ≠ v3</div>
            <div className="rounded-[4px] border-2 border-[#10231F] bg-[#E6F1EB] px-3 py-2.5">c3: v2 ≠ v3</div>
          </div>
        </div>
      </div>

      {error && <ErrorBanner message={error} />}
      {loading && <QuantumLoader label="Executing 9-qubit Mini-Sudoku Grover circuit..." />}

      {data && !loading && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              label="combined valid probability"
              value={`${(data.combined_valid_probability * 100).toFixed(2)}%`}
              sublabel={`Theory: ${(data.theoretical_valid_probability * 100).toFixed(2)}% (r=${data.iterations})`}
              accent="rose"
            />
            <StatCard
              label="board |0110⟩"
              value={`${(data.probability_0110 * 100).toFixed(2)}%`}
              sublabel={`${data.counts_0110} / ${data.shots} shots`}
              accent="amber"
            />
            <StatCard
              label="board |1001⟩"
              value={`${(data.probability_1001 * 100).toFixed(2)}%`}
              sublabel={`${data.counts_1001} / ${data.shots} shots`}
              accent="cyan"
            />
            <StatCard
              label="ancilla uncomputation"
              value={data.oracle_verification.ancillas_uncomputed ? "100% Clean" : "Entangled"}
              sublabel={`P(anc=00000) = ${data.oracle_verification.ancilla_zero_probability.toFixed(6)}`}
              accent="indigo"
              icon={<ShieldCheck className="h-4 w-4" />}
            />
          </div>

          <div className="grid gap-6 lg:grid-cols-3">
            <div className="grid gap-4 sm:grid-cols-2 lg:col-span-2">
              <SudokuBoardCard
                bitstring="0110"
                isValid={true}
                probability={data.probability_0110}
                counts={data.counts_0110}
                delay={0.0}
              />
              <SudokuBoardCard
                bitstring="1001"
                isValid={true}
                probability={data.probability_1001}
                counts={data.counts_1001}
                delay={0.08}
              />
            </div>

            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                1 vs. 2 iteration comparison
              </h3>
              <div className="space-y-2.5 text-xs">
                {data.comparison.map((row) => (
                  <div
                    key={row.iterations}
                    className={`rounded-[4px] border-2 border-[#10231F] p-3 ${
                      row.iterations === data.iterations ? "bg-[#C8F04A]" : "bg-[#E6F1EB]"
                    }`}
                  >
                    <div className="flex items-center justify-between font-mono font-bold text-[#10231F]">
                      <span>r = {row.iterations} iteration(s)</span>
                      <span>{(row.combined_valid_probability * 100).toFixed(2)}%</span>
                    </div>
                    <div className="mt-1 flex justify-between font-mono text-[#10231F]/85">
                      <span>Theory: {(row.theoretical_valid_probability * 100).toFixed(2)}%</span>
                      <span>CX: {row.transpiled_cx_count}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="lab-card p-5">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <h3 className="font-display text-lg font-bold text-[#10231F]">
                All 16 board configurations — measurement histogram
              </h3>
              <div className="flex items-center gap-3 font-mono text-xs text-[#10231F]">
                <span className="inline-flex items-center gap-1.5">
                  <span className="inline-block h-3 w-3 border border-[#10231F] bg-[#B83A12]" />
                  Valid (0110, 1001)
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <span className="inline-block h-3 w-3 border border-[#10231F] bg-[#2533C9]" />
                  Invalid
                </span>
              </div>
            </div>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={histData} margin={{ top: 18, right: 8, left: 0, bottom: 14 }}>
                  <CartesianGrid stroke="#CFE2D8" strokeDasharray="3 3" vertical={false} />
                  <XAxis
                    dataKey="board"
                    stroke="#10231F"
                    tick={{ fill: "#10231F", fontSize: 10, fontFamily: "Space Mono" }}
                    angle={-35}
                    textAnchor="end"
                    height={44}
                  />
                  <YAxis
                    domain={[0, 65]}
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
                    formatter={(val: number, _n, p) => [
                      `${val}% (${p.payload.counts} shots)`,
                      p.payload.isValid ? "Valid Sudoku Board" : "Invalid Board",
                    ]}
                  />
                  <Bar dataKey="probability" isAnimationActive={!reduced} animationDuration={500} radius={[2, 2, 0, 0]}>
                    {histData.map((entry) => (
                      <Cell key={entry.board} fill={entry.isValid ? "#B83A12" : "#2533C9"} />
                    ))}
                    <LabelList
                      dataKey="probability"
                      position="top"
                      formatter={(v: number) => (v >= 5 ? `${v.toFixed(1)}%` : "")}
                      style={{ fill: "#10231F", fontSize: 10, fontFamily: "Space Mono", fontWeight: 700 }}
                    />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {showClassical && (
            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                Classical constraint checker verification (all 16 boards)
              </h3>
              <div className="grid gap-2 sm:grid-cols-4 md:grid-cols-8">
                {data.classical_evaluations.map((ev) => (
                  <div
                    key={ev.bitstring}
                    className={`rounded-[4px] border-2 border-[#10231F] p-2.5 text-center font-mono text-xs ${
                      ev.is_valid ? "bg-[#C8F04A] font-bold text-[#10231F]" : "bg-[#E6F1EB] text-[#10231F]"
                    }`}
                  >
                    <div className="flex items-center justify-center gap-1">
                      {ev.is_valid && <Check className="h-3.5 w-3.5 stroke-[3]" />}
                      {ev.bitstring}
                    </div>
                    <div className="mt-0.5 text-[10px]">{ev.satisfied_count}/4 rules</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          <CircuitViewerPanel circuit={data.circuit} title="Full 9-qubit Mini-Sudoku Grover circuit" />
        </div>
      )}
    </div>
  );
};
