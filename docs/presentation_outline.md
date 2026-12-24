# Internship Presentation Outline — Project 17

---

## 1. Project Title
**Quantum Search Lab: Grover's Search Algorithm & 2×2 Binary Mini-Sudoku Quantum Solver**

---

## 2. Project Level
**Intermediate-to-Advanced Academic Internship Project** (Quantum Algorithms, Circuit Synthesis, Noise Modeling & Full-Stack Scientific Visualization)

---

## 3. Problem Statement
Searching an unstructured database of $N = 2^n$ items classically requires $O(N)$ queries on average ($(N+1)/2$) and $N$ queries in the worst case. Similarly, solving combinatorial constraint-satisfaction problems (like Sudoku) requires testing assignments until all constraints pass. We need an interactive, verifiable quantum computing laboratory that demonstrates how Grover's algorithm achieves a quadratic $O(\sqrt{N})$ query reduction—including phase marking, amplitude amplification, overshooting limits, ancilla-based constraint solving, and real hardware noise degradation.

---

## 4. Project Overview
**Quantum Search Lab** is a full-stack quantum engineering workbench powered by **Qiskit 2.6.3**, **Qiskit Aer 0.18.4**, **FastAPI**, and an animated **React + TypeScript** UI across 10 interactive laboratories:
1. Overview Dashboard
2. Grover Search Studio
3. Amplitude Amplification & Overshooting Lab
4. 2×2 Mini-Sudoku Quantum Solver
5. Oracle Explorer
6. Diffuser Explorer
7. Classical vs. Quantum Benchmark Lab
8. Aer Noise Laboratory
9. Circuit Explorer
10. Quantum Learning Center

Every chart, probability, histogram, and circuit diagram is computed dynamically from real Qiskit circuits—never fabricated.

---

## 5. Quantum Computing Concepts Used
- **Qubits & Superposition**: Preparing $N = 2^n$ uniform states via Hadamard gates $H^{\otimes n}|0\rangle^{\otimes n}$.
- **Phase Oracles & Phase Kickback**: Marking targets as $(-1)^{f(x)}|x\rangle$ using `X`-framed multi-controlled $Z$ and $|-\rangle$ kickback ancillas.
- **Grover Diffusion Operator**: Inversion about the mean $D = 2|s\rangle\langle s| - I$ reflecting amplitudes via $\alpha_x \mapsto 2\mu - \alpha_x$.
- **Amplitude Amplification & Optimal Iterations**: $P(r) = \sin^2((2r+1)\theta)$ with $\sin(\theta)=\sqrt{M/N}$ and $r^* \approx \lfloor(\pi/4)\sqrt{N/M}\rfloor$.
- **Amplitude Overshooting**: Over-rotation past $\pi/2$ causing success probability to fall when $r > r^*$.
- **Boolean SAT, Ancilla Qubits & Uncomputation**: Computing 4 XOR clauses with CNOTs into scratch ancillas and reversing them so ancillas disentangle back to $|0\rangle$.
- **Depolarizing Noise & Transpilation**: Decomposing multi-controlled gates into `['u', 'cx']` and measuring fidelity loss under two-qubit gate errors.

---

## 6. Tools and Technologies
- **Quantum**: Python `3.12.10`, Qiskit `2.6.3` (`QuantumCircuit`, `Statevector`, `StatevectorSampler`, `transpile`), Qiskit Aer `0.18.4` (`AerSimulator`, `NoiseModel`, `depolarizing_error`).
- **Data & Plotting**: NumPy `2.5.5`, Pandas `3.1.2`, Matplotlib `3.11.2`, `pylatexenc` `2.11`, Plotly `7.2.0`.
- **Web Stack**: FastAPI `0.168.4`, Uvicorn `0.58.0`, React `19`, TypeScript `5.7`, Vite `6`, Tailwind CSS `4`, Framer Motion `12`, Recharts `2`.
- **QA & Tooling**: Pytest `9.2.0` (`50` automated tests), `httpx`, Git.

---

## 7. Methodology / Implementation
1. **Modular Quantum Core (`quantum/`)**: Built dynamic search-space generator, target phase oracle, verified diffuser, optimal iteration calculator, modular Grover engine, and 9-qubit Mini-Sudoku oracle.
2. **Dual Simulation Backends (`simulators/`)**: Used `Statevector` + `StatevectorSampler` for ideal runs and transpiled `['u', 'cx']` execution on `AerSimulator` for noisy runs.
3. **Classical Baselines & Experiments (`benchmarks/`, `experiments/`)**: Ran sequential classical search baselines alongside Grover sweeps (`r = 1..5`), Mini-Sudoku (`r = 1` vs `r = 2`), and depolarizing noise sweeps (`0%–5%`).
4. **Full-Stack Web Platform (`api/`, `frontend/`)**: Connected REST API endpoints to an animated Midnight Quantum React + TypeScript interface and verified all 50 automated tests plus live browser QA.

---

## 8. Code with Comments and Explanations
Key walk-through files for live evaluation:
- `quantum/phase_oracle.py` (`create_target_oracle`) — Demonstrates little-endian bit reversal (`reversed(target_string)`), `X` framing around `apply_multi_controlled_z`, and uncomputing `X`.
- `quantum/diffuser.py` (`create_diffuser`) — Demonstrates $H \to X \to C^{n-1}Z \to X \to H$ and exact unitary verification against $2|s\rangle\langle s| - I$.
- `quantum/sudoku_oracle.py` (`create_sudoku_oracle`) — Shows 4 variable qubits, 4 clause ancillas, `out` in $|-\rangle$, 4 XOR `cx` pairs, `mcx`, and reverse-order uncomputation.
- `quantum/grover_engine.py` (`run_grover`) — Shows how both simple target oracles and 9-qubit Sudoku oracles execute through one unified loop.

---

## 9. Results and Outputs
- **4-Qubit Grover (`target="1011"`, 1024 shots)**:
  - `r=0`: `5.76%` | `r=1`: `48.93%` | `r=2`: `90.04%` | **`r=3` (Optimal): `96.09%`** (`984/1024`) | `r=4`: `55.96%` | `r=5`: `12.40%` (overshooting drop of `83.69` pts).
- **2×2 Mini-Sudoku (`1024 shots`)**:
  - `r=1`: `77.54%` valid (`394` `0110` + `400` `1001`).
  - **`r=2` (Optimal): `95.12%` valid** (`524` `0110` + `450` `1001`, theoretical `94.53%`), with `100%` ancilla uncomputation (`P(anc=00000) = 1.0`).
- **Classical vs. Quantum Benchmarking (`n=2..6`)**:
  - Queries at $n=6$ ($N=64$): `32.5` classical avg (`64` worst) vs. `6` Grover oracle queries (`5.42×` speedup vs. avg).
- **Aer Noise (`2%` CX depolarizing error)**:
  - Simple Grover (`84 CX`): `96.19%` → `28.32%` (`TVD = 0.6787`).
  - Mini-Sudoku (`100 CX`): `94.43%` → `30.57%` (`TVD = 0.6387`).
- **Artifacts**: `results/benchmark_results.csv`, `results/experiments/*.csv`, `results/charts/*.png`, and `results/charts/screenshots/*.png`.

---

## 10. Observations and Learnings
1. **Phase Alone Cannot Be Measured**: Measuring immediately after a phase oracle always yields uniform $1/N$ counts; the diffuser is essential to convert phase inversions into amplitude interference.
2. **More Iterations ≠ Better Accuracy**: Grover search is periodic; exceeding $r^*$ causes overshooting.
3. **Uncomputation Is Essential**: Skipping uncomputation leaves ancillas entangled with variables and ruins interference.
4. **Query Complexity ≠ Simulator Runtime**: Classical simulation of $n$ qubits scales exponentially ($2^n$ amplitudes), so CPU simulator runtime grows even while quantum oracle queries scale quadratically slower ($O(\sqrt{N})$).
5. **Multi-Controlled Gates Dominate Hardware Noise**: Decomposing $C^3Z$ and $C^4X$ produces 84–100 `cx` gates whose cumulative 2% error washes out amplification.

---

## 11. Challenges and Limitations
- **Qiskit 2.x API Migration**: Adapted from legacy Qiskit `execute()` / `Aer.get_backend()` patterns to Qiskit `2.6.3` `StatevectorSampler` (`PUB` data extraction) and `AerSimulator` with explicit `['u', 'cx']` transpilation.
- **Headless Matplotlib Rendering**: Prevented `TkAgg` `TclError` in headless environments by enforcing `matplotlib.use("Agg")`.
- **NISQ Hardware Limits**: Without quantum error correction, deep transpiled circuits degrade rapidly above ~1%–2% two-qubit gate error.
- **Classical Simulation Ceiling**: Interactive qubit counts are bounded (`2–8` qubits) due to $O(2^n)$ memory scaling on classical hardware.

---

## 12. Conclusion and Future Scope
**Conclusion**: Project 17 successfully delivers a mathematically verified, reproducible, and interactive Quantum Search Laboratory uniting Grover's search theory, constraint-based Mini-Sudoku solving, complexity benchmarking, and realistic NISQ noise analysis.

**Future Scope**:
- Scale to 4×4 Sudoku or general 3-SAT Boolean formulas using optimized ancilla-reuse and relative-phase Toffoli (`RCCX`) decompositions to cut `cx` gate depth.
- Integrate error mitigation techniques (Zero-Noise Extrapolation / readout calibration) and real IBM Quantum Runtime hardware execution.
- Implement Quantum Counting (Phase Estimation + Grover) to estimate unknown solution counts $M$ dynamically before choosing $r^*$.

---

## References & AI Acknowledgment
- Grover, L. K. (1996), *A fast quantum mechanical algorithm for database search*, STOC '96.
- Nielsen, M. A., & Chuang, I. L. (2010), *Quantum Computation and Quantum Information*.
- IBM Qiskit SDK 2.x & Qiskit Aer Documentation.
- *AI Assistance Acknowledgment*: Assisted by an AI coding agent for boilerplate structuring, UI animations, and test scaffolding; all circuit implementations, Statevector proofs, Aer noise runs, and 50 automated tests were independently executed and verified.
