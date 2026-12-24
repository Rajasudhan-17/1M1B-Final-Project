import React, { useEffect, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { Download } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../api/client";
import { ErrorBanner, QuantumLoader, SectionHeader, StatCard } from "../components/QuantumPrimitives";
import type { BenchmarkResponse } from "../types/quantum";

export const BenchmarkLabPage: React.FC = () => {
  const [maxQubits, setMaxQubits] = useState(6);
  const [shots, setShots] = useState(1024);
  const [data, setData] = useState<BenchmarkResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const reduced = useReducedMotion();

  const run = async () => {
    setLoading(true);
    setError(null);
    try {
      setData(await api.runBenchmarks({ max_qubits: maxQubits, shots, seed: 42 }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Benchmark execution failed");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const latest = data?.rows[data.rows.length - 1];

  return (
    <div>
      <SectionHeader
        badge="Section 6 · Classical vs. Quantum Complexity"
        title="Benchmark lab"
        subtitle="Compare classical unstructured search O(N) against Grover query complexity O(√N), while tracking transpiled CX scaling and CPU simulator runtime."
        actions={
          <a
            href="/api/benchmarks/download"
            download="benchmark_results.csv"
            className="lab-gate inline-flex items-center gap-2 px-4 py-2 font-mono text-xs font-bold"
          >
            <Download className="h-4 w-4" /> Download CSV
          </a>
        }
      />

      <div className="lab-card mb-6 p-5">
        <h2 className="font-display mb-4 text-lg font-bold text-[#10231F]">Set up benchmark suite</h2>
        <div className="flex flex-wrap items-end gap-4">
          <div>
            <label htmlFor="bench-max" className="block font-mono text-xs font-bold text-[#10231F]">
              Max qubit count
            </label>
            <select
              id="bench-max"
              value={maxQubits}
              onChange={(e) => setMaxQubits(Number(e.target.value))}
              className="mt-1.5 block min-h-[44px] min-w-[200px] rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            >
              {[4, 5, 6].map((n) => (
                <option key={n} value={n}>
                  2 to {n} qubits (up to N = {1 << n})
                </option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="bench-shots" className="block font-mono text-xs font-bold text-[#10231F]">
              Shots per circuit
            </label>
            <select
              id="bench-shots"
              value={shots}
              onChange={(e) => setShots(Number(e.target.value))}
              className="mt-1.5 block min-h-[44px] min-w-[110px] rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            >
              {[512, 1024, 2048].map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>
          <button
            type="button"
            onClick={run}
            disabled={loading}
            className="inline-flex min-h-[44px] items-center gap-2 rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-5 py-2 font-mono text-sm font-bold text-[#10231F] shadow-[3px_3px_0_#10231F] transition hover:-translate-y-0.5"
          >
            Run benchmark ▶
          </button>
        </div>
      </div>

      {error && <ErrorBanner message={error} />}
      {loading && <QuantumLoader label="Benchmarking classical search and Qiskit Grover circuits..." />}

      {data && latest && !loading && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              label={`max space (n = ${latest.num_qubits})`}
              value={`${latest.search_space_size} states`}
              sublabel={`Grover: ${latest.quantum_oracle_queries} queries vs Avg ${latest.classical_avg_queries}`}
              accent="cyan"
            />
            <StatCard
              label="query speedup (avg / worst)"
              value={`${latest.query_speedup_vs_avg.toFixed(2)}× / ${latest.query_speedup_vs_worst.toFixed(2)}×`}
              sublabel="Oracle query reduction per run"
              accent="amber"
            />
            <StatCard
              label="transpiled CX gates"
              value={latest.transpiled_cx_count}
              sublabel={`Logical depth ${latest.circuit_depth} → Transpiled ${latest.transpiled_depth}`}
              accent="rose"
            />
            <StatCard
              label="simulator vs. classical CPU"
              value={`${latest.quantum_simulation_time_ms.toFixed(1)} ms`}
              sublabel={`Classical CPU: ${latest.classical_time_ms.toFixed(3)} ms (${latest.measurement_shots} shots)`}
              accent="indigo"
            />
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                Oracle queries per run: classical vs. Grover
              </h3>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.rows}>
                    <CartesianGrid stroke="#CFE2D8" strokeDasharray="3 3" vertical={false} />
                    <XAxis
                      dataKey="search_space_size"
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontFamily: "Space Mono", fontSize: 11 }}
                    />
                    <YAxis stroke="#10231F" tick={{ fill: "#10231F", fontFamily: "Space Mono", fontSize: 11 }} />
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
                    <Legend wrapperStyle={{ fontFamily: "Space Mono", fontSize: 11, color: "#10231F" }} />
                    <Bar dataKey="classical_worst_queries" name="Classical Worst O(N)" fill="#10231F" isAnimationActive={!reduced} />
                    <Bar dataKey="classical_avg_queries" name="Classical Avg" fill="#2533C9" isAnimationActive={!reduced} />
                    <Bar dataKey="quantum_oracle_queries" name="Grover O(√N)" fill="#B83A12" isAnimationActive={!reduced} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="lab-card p-5">
              <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
                Transpiled depth & CX gate scaling
              </h3>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data.rows}>
                    <CartesianGrid stroke="#CFE2D8" strokeDasharray="3 3" />
                    <XAxis
                      dataKey="num_qubits"
                      stroke="#10231F"
                      tick={{ fill: "#10231F", fontFamily: "Space Mono", fontSize: 11 }}
                    />
                    <YAxis stroke="#10231F" tick={{ fill: "#10231F", fontFamily: "Space Mono", fontSize: 11 }} />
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
                    <Line type="monotone" dataKey="circuit_depth" name="Logical Depth" stroke="#10231F" strokeWidth={2.5} isAnimationActive={!reduced} />
                    <Line type="monotone" dataKey="transpiled_depth" name="Transpiled Depth" stroke="#2533C9" strokeWidth={2.5} isAnimationActive={!reduced} />
                    <Line type="monotone" dataKey="transpiled_cx_count" name="Transpiled CX" stroke="#B83A12" strokeWidth={2.5} isAnimationActive={!reduced} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="lab-card overflow-x-auto p-5">
            <h3 className="font-display mb-3 text-lg font-bold text-[#10231F]">
              Recorded benchmark metrics
            </h3>
            <table className="w-full text-left font-mono text-xs text-[#10231F]">
              <thead className="border-b-2 border-[#10231F] bg-[#E6F1EB]">
                <tr>
                  <th className="px-2 py-2.5">n</th>
                  <th className="px-2 py-2.5">N</th>
                  <th className="px-2 py-2.5">Classical Avg</th>
                  <th className="px-2 py-2.5">Classical Worst</th>
                  <th className="px-2 py-2.5">Grover Queries</th>
                  <th className="px-2 py-2.5">Shots</th>
                  <th className="px-2 py-2.5">Target P</th>
                  <th className="px-2 py-2.5">CX Gates</th>
                  <th className="px-2 py-2.5">Sim Time (ms)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#10231F]/15">
                {data.rows.map((r) => (
                  <tr key={r.num_qubits} className="hover:bg-[#E6F1EB]/70">
                    <td className="px-2 py-2 font-bold">{r.num_qubits}</td>
                    <td className="px-2 py-2">{r.search_space_size}</td>
                    <td className="px-2 py-2">{r.classical_avg_queries}</td>
                    <td className="px-2 py-2">{r.classical_worst_queries}</td>
                    <td className="px-2 py-2 font-bold text-[#B83A12]">{r.quantum_oracle_queries}</td>
                    <td className="px-2 py-2">{r.measurement_shots}</td>
                    <td className="px-2 py-2 font-bold text-[#2533C9]">{(r.target_probability * 100).toFixed(2)}%</td>
                    <td className="px-2 py-2">{r.transpiled_cx_count}</td>
                    <td className="px-2 py-2">{r.quantum_simulation_time_ms.toFixed(1)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="lab-card p-5 text-sm leading-relaxed text-[#10231F]">
            <strong className="font-mono text-[#2533C9]">COMPLEXITY DISTINCTION · </strong>
            {data.explanation}
          </div>
        </div>
      )}
    </div>
  );
};
