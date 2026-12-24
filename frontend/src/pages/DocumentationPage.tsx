import React, { useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { BookOpen, ChevronDown } from "lucide-react";
import { SectionHeader } from "../components/QuantumPrimitives";

const CONCEPTS = [
  {
    title: "1. Qubits",
    formula: "|ψ⟩ = α|0⟩ + β|1⟩,  |α|² + |β|² = 1",
    summary: "Unlike classical bits restricted to 0 or 1, a qubit exists in a normalized linear combination (superposition) of both basis states with complex probability amplitudes α and β.",
    example: "Four qubits form a 2⁴ = 16-dimensional Hilbert space spanning states |0000⟩ through |1111⟩ simultaneously.",
  },
  {
    title: "2. Superposition",
    formula: "|s⟩ = (1/√N) Σ |x⟩,  N = 2ⁿ",
    summary: "Applying quantum gates to a register in superposition operates on all basis states in parallel—the foundation of Grover's search space initialization.",
    example: "For n=4 qubits, every state starts with amplitude +1/4 = 0.25 and probability (0.25)² = 6.25%.",
  },
  {
    title: "3. Hadamard Gates (H)",
    formula: "H|0⟩ = (|0⟩ + |1⟩)/√2,  H|1⟩ = (|0⟩ − |1⟩)/√2",
    summary: "The Hadamard gate converts computational basis states into equal superpositions and converts phase differences back into amplitude interference.",
    example: "Applying H⊗⁴ to |0000⟩ prepares the uniform search state |s⟩.",
  },
  {
    title: "4. Phase Oracle",
    formula: "O|x⟩ = (−1)^{f(x)}|x⟩",
    summary: "A reversible black-box unitary that negates the phase of valid solutions (f(x)=1) while leaving all invalid states unchanged. Measuring immediately after O yields uniform 1/N probabilities.",
    example: "To mark |1011⟩, apply X to q₂ (the '0' bit), run multi-controlled Z, then uncompute X on q₂.",
  },
  {
    title: "5. Phase Kickback",
    formula: "CNOT / MCX onto |−⟩ = (|0⟩ − |1⟩)/√2  ⇒  (−1)^{control}",
    summary: "When a controlled-X gate targets an ancilla in the |−⟩ eigenstate (X|−⟩ = −|−⟩), the (−1) phase kicks back onto the control register whenever all control conditions are true.",
    example: "Used in our 9-qubit Mini-Sudoku oracle to flip valid board phases without ever measuring the board.",
  },
  {
    title: "6. Diffusion Operator",
    formula: "D = 2|s⟩⟨s| − I = H⊗ⁿ(2|0⟩⟨0| − I)H⊗ⁿ",
    summary: "Reflects every state's amplitude across the average amplitude μ: α_x → 2μ − α_x. Negative target amplitudes reflect high above μ while positive unmarked amplitudes shrink.",
    example: "On 4 qubits after marking |1011⟩, μ = +0.2187 and target amplitude jumps from −0.2500 to +0.6875.",
  },
  {
    title: "7. Amplitude Amplification",
    formula: "P(k) = sin²((2k + 1)θ),  sin(θ) = √(M/N)",
    summary: "Repeating (Oracle + Diffuser) rotates the statevector by 2θ per step toward the marked subspace, concentrating probability onto valid answers.",
    example: "For N=16, M=1, probability climbs 6.25% → 47.3% → 90.8% → 96.1% across r=0, 1, 2, 3.",
  },
  {
    title: "8. Optimal Iterations",
    formula: "r* ≈ round(π / (4θ) − 1/2) ≈ ⌊(π/4)√(N/M)⌋",
    summary: "The optimal iteration count depends on both search-space size N and number of solutions M. More marked solutions require fewer iterations.",
    example: "N=16, M=1 peaks at r*=3 (~96.13%); N=16, M=2 (Mini-Sudoku) peaks at r*=2 (~94.53%).",
  },
  {
    title: "9. Amplitude Overshooting",
    formula: "(2r + 1)θ > π/2  ⇒  P(r) decreases",
    summary: "Grover's algorithm is a cyclic rotation, not a monotonic amplifier. Running too many iterations rotates past 90° and drops target probability back down.",
    example: "At r=4 and r=5 for 4-qubit Grover (target 1011), probability drops from 96.1% to 58.2% and 12.5%.",
  },
  {
    title: "10. Boolean Satisfiability (SAT)",
    formula: "f(v0,v1,v2,v3) = (v0⊕v1) ∧ (v0⊕v2) ∧ (v1⊕v3) ∧ (v2⊕v3)",
    summary: "Constraint satisfaction problems encode rules as Boolean clauses. Grover searches the assignment space quadratically faster without knowing the answer beforehand.",
    example: "The 2×2 binary Sudoku encodes 4 inequality XOR clauses satisfied only by 0110 and 1001.",
  },
  {
    title: "11. Ancilla Qubits",
    formula: "|v⟩ ⊗ |c⟩ ⊗ |out⟩",
    summary: "Scratch qubits used to store intermediate logical clause evaluations and kickback targets without overwriting the search variables.",
    example: "Mini-Sudoku uses 4 variable qubits, 4 clause ancillas, and 1 output |−⟩ ancilla (9 qubits total).",
  },
  {
    title: "12. Uncomputation",
    formula: "U_clause† U_kickback U_clause |v⟩|0⟩|0⟩ = (−1)^{f(v)}|v⟩|0⟩|0⟩",
    summary: "Reversing intermediate gate operations restores scratch ancillas back to |0⟩ so they do not stay entangled with search variables—essential for interference across Grover iterations.",
    example: "Reversing the 8 CNOTs and returning |out⟩ to |0⟩ gives P(anc=00000) = 1.000000.",
  },
];

export const DocumentationPage: React.FC = () => {
  const [openIdx, setOpenIdx] = useState<number | null>(0);
  const reduced = useReducedMotion();

  return (
    <div>
      <SectionHeader
        badge="Quantum Learning Center · 12 Core Concepts"
        title="Learning center"
        subtitle="Explore the 12 mathematical and circuit principles powering Grover's algorithm and the 2×2 Mini-Sudoku quantum solver."
      />

      <div className="grid items-start gap-5 md:grid-cols-2">
        {CONCEPTS.map((c, idx) => {
          const isOpen = openIdx === idx;
          return (
            <motion.div
              key={c.title}
              initial={reduced ? false : { opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={reduced ? { duration: 0 } : { delay: idx * 0.025 }}
              className="lab-card p-4"
            >
              <button
                type="button"
                onClick={() => setOpenIdx(isOpen ? null : idx)}
                aria-expanded={isOpen}
                className="flex min-h-[44px] w-full items-center justify-between gap-2 text-left"
              >
                <div className="flex items-center gap-2.5">
                  <BookOpen className="h-4 w-4 shrink-0 text-[#2533C9]" />
                  <span className="font-display text-base font-bold text-[#10231F]">{c.title}</span>
                </div>
                <ChevronDown
                  className={`h-4 w-4 shrink-0 text-[#10231F] transition-transform ${
                    isOpen ? "rotate-180" : ""
                  }`}
                />
              </button>

              <div className="mt-2 rounded-[4px] border-2 border-[#10231F] bg-[#E6F1EB] px-3 py-1.5 font-mono text-xs font-bold text-[#2533C9]">
                {c.formula}
              </div>

              {isOpen && (
                <div className="mt-3 space-y-2.5 border-t-2 border-[#10231F]/15 pt-3 text-sm leading-relaxed text-[#10231F]">
                  <p>{c.summary}</p>
                  <p className="rounded-[4px] border-2 border-[#10231F] bg-[#C8F04A] px-3 py-2 text-xs font-medium text-[#10231F]">
                    <strong className="font-mono">Example: </strong>
                    {c.example}
                  </p>
                </div>
              )}
            </motion.div>
          );
        })}
      </div>
    </div>
  );
};
