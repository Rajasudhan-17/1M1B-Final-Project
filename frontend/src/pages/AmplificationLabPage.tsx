import React, { useEffect, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { Pause, Play, RotateCcw } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../api/client";
import { GroverRotationDial } from "../components/GroverRotationDial";
import { ErrorBanner, QuantumLoader, SectionHeader, StatCard } from "../components/QuantumPrimitives";
import type { AmplificationResponse } from "../types/quantum";

export const AmplificationLabPage: React.FC = () => {
  const [numQubits, setNumQubits] = useState(4);
  const [target, setTarget] = useState("1011");
  const [maxIterations, setMaxIterations] = useState(5);
  const [shots, setShots] = useState(1024);
  const [selectedIdx, setSelectedIdx] = useState(3);
  const [playing, setPlaying] = useState(false);
  const [ampStage, setAmpStage] = useState<"initial" | "after_oracle" | "after_diffuser">("after_diffuser");
  const [data, setData] = useState<AmplificationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const reduced = useReducedMotion();

  const runExperiment = async () => {
    setLoading(true);
    setError(null);
    setPlaying(false);
    try {
      const res = await api.runAmplification({
        num_qubits: numQubits,
        targets: [target.trim()],
        max_iterations: maxIterations,
        shots,
        seed: 42,
      });
      setData(res);
      setSelectedIdx(Math.min(res.optimal.recommended_iterations, res.iteration_details.length - 1));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run amplification sweep");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void runExperiment();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!playing || !data || reduced) return;
    const timer = window.setInterval(() => {
      setSelectedIdx((prev) => (prev + 1) % data.iteration_details.length);
    }, 1150);
    return () => window.clearInterval(timer);
  }, [playing, data, reduced]);

  const activeStep = data?.iteration_details[selectedIdx];
  const stageAmps = data ? data.amplitude_stages[ampStage] : {};
  const amplitudeBars = Object.entries(stageAmps).map(([state, amp]) => ({
    state,
    amplitude: Number(amp.toFixed(4)),
    isTarget: data?.targets.includes(state) ?? false,
  }));

  const stepHistData = activeStep
    ? Object.entries(activeStep.probabilities).map(([state, prob]) => ({
        state,
        probability: Number((prob * 100).toFixed(2)),
        isTarget: data?.targets.includes(state) ?? false,
      }))
    : [];

  const iterBars = data
    ? data.iteration_details.map((step) => ({
        label: `r=${step.iterations}`,
        iterations: step.iterations,
        measured: Number((step.measured_probability * 100).toFixed(1)),
        theory: Number((step.theoretical_probability * 100).toFixed(1)),
        isOptimal: step.iterations === data.optimal.recommended_iterations,
      }))
    : [];

  return (
    <div>
      <SectionHeader
        badge="Section 4 · Amplitude Amplification & Overshooting"
        title="Amplification lab"
        subtitle="Three steps reach the peak for 4 qubits. Extra iterations rotate past 90° and overshoot."
      />

      {/* Set up the run card (Reference Page 2) */}
      <div className="lab-card mb-6 p-5">
        <h2 className="font-display mb-4 text-lg font-bold text-[#10231F]">Set up the run</h2>
        <div className="grid items-end gap-4 md:grid-cols-5">
          <div>
            <label htmlFor="amp-qubits" className="block font-mono text-xs font-bold text-[#10231F]">
              Qubits
            </label>
            <select
              id="amp-qubits"
              value={numQubits}
              onChange={(e) => {
                const n = Number(e.target.value);
                setNumQubits(n);
                setTarget(n === 4 ? "1011" : "0".repeat(n - 1) + "1");
              }}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            >
              {[2, 3, 4, 5].map((n) => (
                <option key={n} value={n}>
                  {n} qubits (N={1 << n})
                </option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="amp-target" className="block font-mono text-xs font-bold text-[#10231F]">
              Target
            </label>
            <input
              id="amp-target"
              value={target}
              onChange={(e) => setTarget(e.target.value)}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            />
          </div>
          <div>
            <label htmlFor="amp-max" className="block font-mono text-xs font-bold text-[#10231F]">
              Max iterations
            </label>
            <input
              id="amp-max"
              type="number"
              min={2}
              max={10}
              value={maxIterations}
              onChange={(e) => setMaxIterations(Number(e.target.value))}
              className="mt-1.5 min-h-[44px] w-full rounded-[4px] border-2 border-[#10231F] bg-[#FBFDFC] px-3 py-2 font-mono text-sm text-[#10231F]"
            />
          </div>
          <div>
            <label htmlFor="amp-shots" className="block font-mono text-xs font-bold text-[#10231F]">
              Shots
            </label>
            <select
              id="amp-shots"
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
              onClick={runExperiment}
              disabled={loading}
              className="inline-flex min-h-[44px] w-full items-center justify-center gap-2 whitespace-nowrap rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-4 py-2 font-mono text-sm font-bold text-[#10231F] shadow-[3px_3px_0_#10231F] transition hover:-translate-y-0.5 disabled:cursor-wait disabled:bg-[#E6F1EB]"
            >
              Run sweep ▶
            </button>
          </div>
        </div>
      </div>

      {error && <ErrorBanner message={error} />}
      {loading && <QuantumLoader label="Executing separate Grover circuits for each iteration..." />}

      {data && activeStep && !loading && (
        <div className="space-y-6">
          {/* Two Main Cards: State rotation dial + Probability by iteration bar chart */}
          <div className="grid gap-6 lg:grid-cols-12">
            <div className="lg:col-span-5">
              <GroverRotationDial
                angleDeg={activeStep.rotation_angle_deg}
                iterations={activeStep.iterations}
                optimalIterations={data.optimal.recommended_iterations}
                probability={activeStep.measured_probability}
              />
            </div>

            <div className="lab-card flex flex-col justify-between p-5 lg:col-span-7">
              <div>
                <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                  <h3 className="font-display text-lg font-bold text-[#10231F]">
                    Probability by iteration (measured vs. theory)
                  </h3>
                  <div className="flex items-center gap-2">
                    {!reduced && (
                      <button
                        type="button"
                        onClick={() => setPlaying((p) => !p)}
                        className="lab-gate inline-flex items-center gap-1.5 px-3 py-1.5 font-mono text-xs font-bold"
                      >
                        {playing ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
                        {playing ? "Pause" : "Animate"}
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => {
                        setPlaying(false);
                        setSelectedIdx(0);
                      }}
                      className="lab-gate inline-flex items-center gap-1 px-3 py-1.5 font-mono text-xs font-bold"
                    >
                      <RotateCcw className="h-3.5 w-3.5" /> r=0
                    </button>
                  </div>
                </div>

                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={iterBars} margin={{ top: 22, right: 10, left: 0, bottom: 5 }}>
                      <CartesianGrid stroke="#CFE2D8" strokeDasharray="3 3" vertical={false} />
                      <XAxis
                        dataKey="label"
                        stroke="#10231F"
                        tick={{ fill: "#10231F", fontFamily: "Space Mono", fontSize: 12 }}
                      />
                      <YAxis
                        domain={[0, 108]}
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
                        formatter={(val: number, _name, p) => [
                          `${val}% (Theory ${p.payload.theory}%)`,
                          p.payload.isOptimal ? "Optimal Iteration" : "Iteration",
                        ]}
                      />
                      <Bar
                        dataKey="measured"
                        isAnimationActive={!reduced}
                        animationDuration={550}
                        radius={[2, 2, 0, 0]}
                      >
                        {iterBars.map((entry) => (
                          <Cell key={entry.label} fill={entry.isOptimal ? "#B83A12" : "#2533C9"} />
                        ))}
                        <LabelList
                          dataKey="measured"
                          position="top"
                          formatter={(v: number) => `${v}%`}
                          style={{ fill: "#10231F", fontFamily: "Space Mono", fontSize: 11, fontWeight: 700 }}
                        />
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <p className="mt-2 font-mono text-xs font-bold text-[#10231F]">
                  r = {data.optimal.recommended_iterations} is optimal (red-orange). Iterations beyond{" "}
                  {data.optimal.recommended_iterations} overshoot.
                </p>
              </div>

              {/* Selectable Iteration Pills */}
              <div className="mt-4 flex flex-wrap gap-2 border-t-2 border-[#10231F]/15 pt-3">
                {data.iteration_details.map((step, idx) => (
                  <button
                    key={step.iterations}
                    type="button"
                    onClick={() => {
                      setPlaying(false);
                      setSelectedIdx(idx);
                    }}
                    className={`min-h-[44px] rounded-[4px] border-2 border-[#10231F] px-3 py-1.5 font-mono text-xs font-bold transition ${
                      idx === selectedIdx
                        ? "bg-[#C8F04A] text-[#10231F] shadow-[3px_3px_0_#10231F]"
                        : "bg-[#FBFDFC] text-[#10231F] hover:bg-[#E6F1EB]"
                    }`}
                  >
                    r={step.iterations} ({(step.measured_probability * 100).toFixed(1)}%)
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Secondary Row: State Histogram + Signed Amplitude Stages */}
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="lab-card p-5">
              <h3 className="font-display text-lg font-bold text-[#10231F]">
                All states at iteration r = {activeStep.iterations}
              </h3>
              <p className="mb-3 font-mono text-xs text-[#2B423D]">
                Target |{data.targets.join(",")}⟩ measured {(activeStep.measured_probability * 100).toFixed(2)}%
                (Theory: {(activeStep.theoretical_probability * 100).toFixed(2)}%)
              </p>
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={stepHistData}>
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
                      domain={[0, 100]}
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
                    <Bar dataKey="probability" isAnimationActive={!reduced} animationDuration={450} radius={[2, 2, 0, 0]}>
                      {stepHistData.map((entry) => (
                        <Cell key={entry.state} fill={entry.isTarget ? "#B83A12" : "#2533C9"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="lab-card p-5">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h3 className="font-display text-lg font-bold text-[#10231F]">
                    Signed amplitude stages (step 1)
                  </h3>
                  <p className="font-mono text-xs text-[#2B423D]">
                    Mean after oracle μ = {data.amplitude_stages.mean_after_oracle.toFixed(4)}
                  </p>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(["initial", "after_oracle", "after_diffuser"] as const).map((st) => (
                    <button
                      key={st}
                      type="button"
                      onClick={() => setAmpStage(st)}
                      className={`min-h-[44px] rounded-[4px] border-2 border-[#10231F] px-2.5 py-1 font-mono text-xs font-bold capitalize ${
                        ampStage === st ? "bg-[#C8F04A] text-[#10231F]" : "bg-[#FBFDFC] text-[#10231F]"
                      }`}
                    >
                      {st.replace("_", " ")}
                    </button>
                  ))}
                </div>
              </div>
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={amplitudeBars}>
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
                    {ampStage === "after_oracle" && (
                      <ReferenceLine y={data.amplitude_stages.mean_after_oracle} stroke="#B83A12" strokeDasharray="4 4" />
                    )}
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
                      {amplitudeBars.map((entry) => (
                        <Cell
                          key={entry.state}
                          fill={entry.amplitude < 0 ? "#B83A12" : entry.isTarget ? "#C8F04A" : "#2533C9"}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="grid gap-5 md:grid-cols-2">
            <StatCard
              label="Why amplification works"
              value={`θ = ${data.theta_deg.toFixed(2)}°`}
              sublabel={data.explanations.amplification}
              accent="cyan"
            />
            <StatCard
              label="Why overshooting happens"
              value={`Peak at r* = ${data.optimal.recommended_iterations}`}
              sublabel={data.explanations.overshooting}
              accent="rose"
            />
          </div>
        </div>
      )}
    </div>
  );
};
