import React, { useEffect, useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { api } from "../api/client";
import { ErrorBanner, QuantumLoader, StatCard } from "../components/QuantumPrimitives";
import { SudokuBoardCard } from "../components/SudokuBoardCard";
import type { OverviewResponse, PageId } from "../types/quantum";

const NUMBER_WORDS: Record<number, string> = {
  1: "one",
  2: "two",
  3: "three",
  4: "four",
  5: "five",
};

const CIRCUIT_STORY = [
  { gate: "H", title: "Superpose", desc: "All states equal" },
  { gate: "Uf", title: "Mark", desc: "Flip target phase" },
  { gate: "D", title: "Amplify", desc: "Reflect about mean" },
  { gate: "M", title: "Measure", desc: "Read the answer" },
];

export const OverviewDashboard: React.FC<{ onNavigate: (page: PageId) => void }> = ({ onNavigate }) => {
  const [data, setData] = useState<OverviewResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const reduced = useReducedMotion();

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      setData(await api.getOverview());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load overview");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const optimalCount = data?.optimal_iterations.recommended_iterations ?? 3;
  const queryPhrase = `${NUMBER_WORDS[optimalCount] ?? optimalCount} ${optimalCount === 1 ? "query" : "queries"}.`;

  return (
    <div>
      {error && <ErrorBanner message={error} onRetry={load} />}
      {loading && <QuantumLoader label="Loading live Qiskit baseline..." />}

      {data && (
        <div className="space-y-9">
          {/* Hero Row */}
          <section className="grid items-center gap-8 lg:grid-cols-12">
            <div className="lg:col-span-7">
              <h1 className="font-display text-4xl leading-[1.05] font-extrabold tracking-tight text-[#10231F] sm:text-6xl">
                Find one answer
                <br />
                in{" "}
                <span className="inline-block bg-[#C8F04A] px-2.5 py-0.5 text-[#10231F]">
                  {queryPhrase}
                </span>
              </h1>
              <p className="mt-5 max-w-xl text-base leading-relaxed text-[#1F3530] sm:text-lg">
                Grover search on {data.default_search_space.total_states} states, run live on Qiskit.
                Watch wrong answers cancel and the right one grow.
              </p>
              <div className="mt-6 flex flex-wrap items-center gap-3">
                <button
                  type="button"
                  onClick={() => onNavigate("studio")}
                  className="inline-flex min-h-[44px] items-center gap-2 rounded-[4px] border-2 border-[#10231F] bg-[#10231F] px-6 py-3 font-mono text-sm font-bold text-[#FBFDFC] shadow-[4px_4px_0_#2533C9] transition hover:-translate-y-0.5 hover:bg-[#2533C9]"
                >
                  Run an experiment →
                </button>
              </div>
            </div>

            {/* Ink circle with expanding blue wave rings */}
            <div className="flex items-center justify-center lg:col-span-5">
              <div
                className="relative flex h-60 w-60 items-center justify-center sm:h-64 sm:w-64"
                aria-label={`Measured target probability ${(data.latest_grover.target_probability * 100).toFixed(2)} percent for state ${data.latest_grover.target}`}
              >
                {/* Static outer reference ring (always visible, accessible with reduced motion) */}
                <div
                  aria-hidden="true"
                  className="absolute inset-3 rounded-full border-2 border-[#2533C9]"
                />

                {/* Expanding rings loop when prefers-reduced-motion is off */}
                {!reduced &&
                  [0, 1].map((idx) => (
                    <motion.div
                      key={idx}
                      aria-hidden="true"
                      className="absolute h-36 w-36 rounded-full border-2 border-[#2533C9]"
                      initial={{ scale: 1, opacity: 0.85 }}
                      animate={{ scale: 1.72, opacity: 0 }}
                      transition={{
                        duration: 2.6,
                        repeat: Infinity,
                        delay: idx * 1.3,
                        ease: "easeOut",
                      }}
                    />
                  ))}

                {/* Solid Ink Center Circle */}
                <div className="relative z-10 flex h-36 w-36 flex-col items-center justify-center rounded-full border-2 border-[#10231F] bg-[#10231F] text-center text-[#FBFDFC] sm:h-40 sm:w-40">
                  <span className="font-mono text-2xl font-bold tracking-tight sm:text-[28px]">
                    {(data.latest_grover.target_probability * 100).toFixed(2)}%
                  </span>
                  <span className="mt-1 font-mono text-xs text-[#E6F1EB]/90">
                    |{data.latest_grover.target}⟩ found
                  </span>
                </div>
              </div>
            </div>
          </section>

          {/* Four Large Stat Cards */}
          <section aria-label="Key Quantum Metrics" className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              value={data.default_search_space.total_states}
              label="states searched"
              accent="indigo"
              delay={0.0}
            />
            <StatCard
              value={data.optimal_iterations.recommended_iterations}
              label="optimal iterations"
              accent="cyan"
              delay={0.06}
            />
            <StatCard
              value={`${(data.latest_sudoku.combined_valid_probability * 100).toFixed(2)}%`}
              label="Mini-Sudoku valid"
              accent="amber"
              delay={0.12}
            />
            <StatCard
              value={data.latest_sudoku.valid_boards.length}
              label="Sudoku solutions"
              accent="rose"
              delay={0.18}
            />
          </section>

          {/* Bottom Row: Circuit Story + Both Valid Boards */}
          <section className="grid gap-6 lg:grid-cols-12">
            <motion.div
              initial={reduced ? false : { opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={reduced ? { duration: 0 } : { duration: 0.3, delay: 0.18 }}
              className="lab-card p-6 lg:col-span-7"
            >
              <h2 className="font-display text-lg font-bold text-[#10231F]">The circuit story</h2>
              <div className="mt-5 grid gap-x-6 gap-y-5 sm:grid-cols-3">
                {CIRCUIT_STORY.map((step) => (
                  <div key={step.gate} className="border-l-[3px] border-[#2533C9] pl-3.5">
                    <div className="font-mono text-xs font-bold text-[#2533C9]">{step.gate}</div>
                    <div className="font-display mt-0.5 text-base font-bold text-[#10231F]">
                      {step.title}
                    </div>
                    <div className="mt-0.5 text-xs font-medium text-[#2B423D]">{step.desc}</div>
                  </div>
                ))}
              </div>
            </motion.div>

            <motion.div
              initial={reduced ? false : { opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={reduced ? { duration: 0 } : { duration: 0.3, delay: 0.24 }}
              className="lab-card p-6 lg:col-span-5"
            >
              <div className="flex items-center justify-between gap-2">
                <h2 className="font-display text-lg font-bold text-[#10231F]">Both valid boards</h2>
                <button
                  type="button"
                  onClick={() => onNavigate("sudoku")}
                  className="inline-flex min-h-[44px] items-center rounded-[4px] px-2 font-mono text-xs font-bold text-[#2533C9] underline underline-offset-4 hover:bg-[#C8F04A] hover:text-[#10231F]"
                >
                  Open Sudoku →
                </button>
              </div>
              <div className="mt-4 flex flex-wrap items-center gap-6">
                {data.latest_sudoku.valid_boards.map((board, idx) => (
                  <SudokuBoardCard
                    key={board}
                    bitstring={board}
                    isValid={true}
                    compact={true}
                    probability={
                      board === "0110"
                        ? data.latest_sudoku.probability_0110
                        : data.latest_sudoku.probability_1001
                    }
                    delay={idx * 0.1}
                  />
                ))}
              </div>
            </motion.div>
          </section>
        </div>
      )}
    </div>
  );
};
