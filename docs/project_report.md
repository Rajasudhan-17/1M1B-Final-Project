# Project Report — Project 17: Grover's Search Algorithm & Mini-Sudoku

## 1. Executive Summary
This internship project implements **Quantum Search Lab**, an interactive full-stack quantum computing platform demonstrating Grover's unstructured search algorithm, quantum phase oracles, amplitude amplification, geometric overshooting, a 9-qubit 2×2 binary Mini-Sudoku constraint solver, classical-vs-quantum query benchmarking, and Qiskit Aer noise degradation analysis. All circuits and measurements are executed live using **Qiskit 2.6.3** and **Qiskit Aer 0.18.4**, paired with a **FastAPI** backend and an animated **React + TypeScript** scientific interface.

---

## 2. Problem Statement & Objectives
Classical search over $N$ unstructured items requires $O(N)$ queries on average ($(N+1)/2$ for a unique solution) and $N$ queries in the worst case. When solving constraint satisfaction problems such as Sudoku without prior knowledge of the answer, classical brute force must inspect candidates sequentially.

Project objectives achieved:
1. Dynamic $N = 2^n$ search-space generation and target validation.
2. Reusable phase oracles (`create_target_oracle`, `create_multi_target_oracle`) using $X$ framing and multi-controlled $Z$.
3. Mathematically verified diffusion operator (`create_diffuser`) implementing $D = 2|s\rangle\langle s| - I$.
4. Modular Grover engine (`run_grover`) supporting both target oracles and ancilla-based constraint oracles.
5. Optimal iteration optimization (`calculate_optimal_iterations`) handling $M=0$, $M=N$, and general $M/N$.
6. Experimental verification of amplitude amplification and overshooting (`r = 1..5` for `n = 4, target = 1011`).
7. Complete 9-qubit 2×2 binary Mini-Sudoku oracle and solver (`0110` and `1001`) with verified ancilla uncomputation.
8. Classical vs. quantum query benchmarking and Qiskit Aer depolarizing noise analysis.

---

## 3. System Design & Quantum Methodology

### 3.1 Target Phase Oracle & Diffuser
- **Phase Oracle**: Applies `X` gates to qubits corresponding to `'0'` bits in `reversed(target_string)` (matching Qiskit little-endian order), applies $C^{n-1}Z$ via `H - MCX - H`, and uncomputes `X`. Statevector checks confirm only the marked basis state flips to $-1/\sqrt{N}$ while measurement probabilities remain uniform at $1/N$.
- **Diffuser**: Applies $H^{\otimes n} \to X^{\otimes n} \to C^{n-1}Z \to X^{\otimes n} \to H^{\otimes n}$ (with `global_phase = pi`). Matrix checks confirm exact equivalence to $2|s\rangle\langle s| - I$ and statevector checks confirm exact $\alpha_x \mapsto 2\mu - \alpha_x$ reflection.

### 3.2 2×2 Binary Mini-Sudoku Quantum Solver
A 2×2 binary board $(v_0, v_1, v_2, v_3)$ must satisfy four pairwise inequality rules:
- $v_0 \ne v_1$, $v_0 \ne v_2$, $v_1 \ne v_3$, $v_2 \ne v_3$

The quantum oracle uses **9 qubits**:
- `v[0..3]`: 4 variable qubits initialized in uniform superposition $H^{\otimes 4}|0\rangle^{\otimes 4}$.
- `c[0..3]`: 4 clause ancillas storing $v_a \oplus v_b$ via `CNOT` pairs.
- `out[0]`: 1 output ancilla prepared in $|-\rangle = HX|0\rangle$.

When all four clauses equal `1`, `mcx(c[0..3], out[0])` kicks back a $-1$ phase onto valid boards. Reversing all `CNOT` pairs and returning `out[0]` to $|0\rangle$ leaves all 5 scratch ancillas unentangled ($P(\text{anc}=00000) = 1.000000$). Running $r=2$ Grover iterations amplifies `0110` and `1001` from $12.5\%$ combined uniform probability to **$95.12\%$** measured ($94.53\%$ theoretical).

---

## 4. Key Experimental Findings

1. **Amplitude Amplification & Overshooting (`n=4, target="1011"`)**:
   Measured target probability rose from `5.76%` (`r=0`) to `48.93%` (`r=1`), `90.04%` (`r=2`), and peaked at `96.09%` (`r=3`), matching $\sin^2((2k+1)\theta)$ (`96.13%`). At `r=4` and `r=5`, over-rotation caused probability to fall to `55.96%` and `12.40%`.
2. **Mini-Sudoku 1 vs. 2 Iterations**:
   Combined valid probability improved from `77.54%` (`r=1`) to `95.12%` (`r=2`, with `0110` at `51.17%` and `1001` at `43.95%`).
3. **Query Complexity vs. Classical Simulator Time (`n=2..6`)**:
   Grover oracle queries grew sub-linearly (`1, 2, 3, 4, 6`) compared to classical average queries (`2.5, 4.5, 8.5, 16.5, 32.5`)—a `5.42×` average query reduction at $n=6$. However, classical simulation wall-clock time increased (`20.5 ms` to `130.0 ms`) because classical CPUs simulate $2^n$ state amplitudes and transpiled `cx` gates scale rapidly (`2 -> 24 -> 84 -> 288 -> 984`).
4. **Impact of Two-Qubit Depolarizing Noise (`2% CX error`)**:
   After decomposing multi-controlled gates into native `['u', 'cx']` operations, 3-iteration 4-qubit Grover required `84 CX` gates and Mini-Sudoku (`r=2`) required `100 CX` gates. Under 2% two-qubit depolarizing noise, valid-solution probability dropped from `96.19%` to `28.32%` (Grover) and from `94.43%` to `30.57%` (Mini-Sudoku), approaching uniform random guessing by `5%` error.

---

## 5. Quality Assurance
- **50 automated Pytest tests** passed (`50 passed in 23.87s`) covering quantum mathematics, statevectors, samplers, Aer noise, classical benchmarks, and FastAPI endpoints.
- **TypeScript + Vite build** passed with zero errors.
- **Live Browser QA** verified all 10 interactive React pages, error states, CSV export, and mobile responsiveness (`390×844` and `1440×900`) with zero console errors.

---

## 6. External References & AI Assistance Acknowledgment
1. L. K. Grover, *"A fast quantum mechanical algorithm for database search,"* Proceedings of the 28th Annual ACM Symposium on Theory of Computing (STOC), 1996.
2. M. A. Nielsen & I. L. Chuang, *Quantum Computation and Quantum Information*, Cambridge University Press, 2010.
3. Qiskit Documentation (Qiskit SDK 2.x & Primitives `StatevectorSampler`): https://quantum.cloud.ibm.com/docs
4. Qiskit Aer Noise Simulation Documentation: https://qiskit.github.io/qiskit-aer/
5. **AI Assistance Disclosure**: Architectural scaffolding, Qiskit 2.x API verification, React/TypeScript UI generation, and test suite drafting were assisted by an AI coding assistant. All quantum circuits, mathematical verifications, simulation runs, noise experiments, and Pytest checks were independently executed and verified against live Qiskit `2.6.3` and Qiskit Aer `0.18.4` outputs in this environment.
