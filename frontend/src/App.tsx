import React, { useState } from "react";
import { AnimatePresence, MotionConfig, motion, useReducedMotion } from "framer-motion";
import { AmplificationLabPage } from "./pages/AmplificationLabPage";
import { BenchmarkLabPage } from "./pages/BenchmarkLabPage";
import { CircuitExplorerPage } from "./pages/CircuitExplorerPage";
import { DiffuserExplorerPage } from "./pages/DiffuserExplorerPage";
import { DocumentationPage } from "./pages/DocumentationPage";
import { GroverStudioPage } from "./pages/GroverStudioPage";
import { NoiseLabPage } from "./pages/NoiseLabPage";
import { OracleExplorerPage } from "./pages/OracleExplorerPage";
import { OverviewDashboard } from "./pages/OverviewDashboard";
import { SudokuLabPage } from "./pages/SudokuLabPage";
import type { PageId } from "./types/quantum";

const NAV_GATES: { id: PageId; label: string; fullName: string }[] = [
  { id: "overview", label: "Home", fullName: "Overview Dashboard" },
  { id: "studio", label: "Studio", fullName: "Grover Search Studio" },
  { id: "amplification", label: "Amplify", fullName: "Amplification Lab" },
  { id: "sudoku", label: "Sudoku", fullName: "Mini-Sudoku Solver" },
  { id: "oracle", label: "Oracle", fullName: "Oracle Explorer" },
  { id: "diffuser", label: "Diffuser", fullName: "Diffuser Explorer" },
  { id: "benchmarks", label: "Bench", fullName: "Benchmark Lab" },
  { id: "noise", label: "Noise", fullName: "Noise Laboratory" },
  { id: "circuits", label: "Circuits", fullName: "Circuit Explorer" },
  { id: "docs", label: "Learn", fullName: "Learning Center" },
];

export const App: React.FC = () => {
  const [activePage, setActivePage] = useState<PageId>("overview");
  const reduced = useReducedMotion();

  const renderPage = () => {
    switch (activePage) {
      case "overview":
        return <OverviewDashboard onNavigate={setActivePage} />;
      case "studio":
        return <GroverStudioPage />;
      case "amplification":
        return <AmplificationLabPage />;
      case "sudoku":
        return <SudokuLabPage />;
      case "oracle":
        return <OracleExplorerPage />;
      case "diffuser":
        return <DiffuserExplorerPage />;
      case "benchmarks":
        return <BenchmarkLabPage />;
      case "noise":
        return <NoiseLabPage />;
      case "circuits":
        return <CircuitExplorerPage />;
      case "docs":
        return <DocumentationPage />;
    }
  };

  return (
    <MotionConfig reducedMotion="user">
      <div className="lab-paper-bg flex min-h-screen flex-col text-[#10231F]">
        {/* Top Quantum Circuit Navigation Bar */}
        <header className="w-full border-b-2 border-[#10231F]/15 bg-[#E6F1EB]/90">
          <div className="mx-auto max-w-6xl px-3 py-3.5 sm:px-6">
            <nav
              aria-label="Primary Quantum Circuit Navigation"
              className="relative flex flex-wrap items-center gap-x-2.5 gap-y-2.5"
            >
              {/* Brand ket */}
              <button
                type="button"
                onClick={() => setActivePage("overview")}
                aria-label="Quantum Search Lab Home"
                className="relative z-10 inline-flex min-h-[44px] shrink-0 items-center rounded-[4px] px-1.5 font-mono text-lg font-bold tracking-tight text-[#10231F] transition hover:bg-[#C8F04A] sm:text-xl"
              >
                |QSL⟩
              </button>

              {/* Wire + 10 Gate Boxes */}
              <div className="relative flex flex-1 flex-wrap items-center justify-between gap-2">
                {/* Continuous dashed blue wire running behind gates */}
                <svg
                  aria-hidden="true"
                  className="pointer-events-none absolute top-1/2 left-0 hidden h-2 w-full -translate-y-1/2 lg:block"
                  preserveAspectRatio="none"
                >
                  <line
                    x1="0"
                    y1="4"
                    x2="100%"
                    y2="4"
                    className="quantum-wire-flow"
                  />
                </svg>

                {NAV_GATES.map((gate) => {
                  const isActive = activePage === gate.id;
                  return (
                    <button
                      key={gate.id}
                      type="button"
                      onClick={() => setActivePage(gate.id)}
                      aria-label={gate.fullName}
                      aria-current={isActive ? "page" : undefined}
                      className={`relative z-10 inline-flex min-h-[44px] items-center justify-center whitespace-nowrap px-2.5 py-2 font-mono text-xs font-bold xl:px-3.5 xl:text-[13px] ${
                        isActive ? "lab-gate-active" : "lab-gate"
                      }`}
                    >
                      {isActive && (
                        <span
                          aria-hidden="true"
                          className="mr-1.5 inline-block h-1.5 w-1.5 rounded-full bg-[#10231F]"
                        />
                      )}
                      {gate.label}
                    </button>
                  );
                })}
              </div>
            </nav>
          </div>
        </header>

        {/* Main Content */}
        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
          <AnimatePresence mode="wait">
            <motion.div
              key={activePage}
              initial={reduced ? false : { opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={reduced ? undefined : { opacity: 0, y: -6 }}
              transition={reduced ? { duration: 0 } : { duration: 0.2 }}
            >
              {renderPage()}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </MotionConfig>
  );
};

export default App;
