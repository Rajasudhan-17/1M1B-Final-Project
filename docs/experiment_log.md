# Experiment Log — Recorded Quantum Simulation Results

All results below were recorded directly from executing Qiskit `2.6.3` (`Statevector`, `StatevectorSampler`) and Qiskit Aer `0.18.4` (`AerSimulator`) in Python `3.12.10`. No theoretical values are reported as measured counts.

---

## Experiment 1 — Search Space & Uniform Superposition (`Phase 1`)

| Qubits ($n$) | Total States ($N=2^n$) | Target | Uniform Statevector Error | Expected $1/N$ | Classical Queries | Classical Avg $(N+1)/2$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2 | 4 | `01` | `1.11e-16` | `0.2500` | 2 | 2.50 |
| 3 | 8 | `001` | `5.55e-17` | `0.1250` | 2 | 4.50 |
| 4 | 16 | `1011` | `4.16e-17` | `0.0625` | 12 | 8.50 |

---

## Experiment 2 — Phase Oracle & Diffuser Verification (`Phase 2`)

- **Target Oracle (`1011`)**: `valid=True`, `|1011⟩` amplitude = `-0.2500`, unmarked `|0000⟩` amplitude = `+0.2500`, immediate post-oracle measurement probabilities remain uniform at `0.0625`. Logical depth `3`, gates `5`, transpiled depth `26`, transpiled `cx` `14`.
- **Grover Diffuser (`n=4`)**: Exact unitary match `Operator(D) == 2|s⟩⟨s| - I` (`True`), inversion-about-mean match (`True`). Mean amplitude before diffusion $\mu = +0.2187$; target amplitude transitions from `-0.2500` to `+0.6875` (`P = 0.4727` after 1 iteration). Logical depth `7`, gates `19`, transpiled depth `27`, transpiled `cx` `14`.

---

## Experiment 3 — 4-Qubit Grover Search (`target="1011"`, `Phase 3 & 4`)

**Configuration**: `n = 4`, `N = 16`, `M = 1`, `shots = 1024`, `seed = 42`, optimal $r^* = 3$ (`expected P = 0.9613`).
- **Baseline (`r = 0`)**: Statevector $P(\text{1011}) = 0.0625$, Measured $P(\text{1011}) = 0.0576$.

| Iterations ($r$) | Target Counts | Measured $P$ | Statevector $P$ | Theoretical $\sin^2((2k+1)\theta)$ | Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 501 / 1024 | `0.489258` | `0.472656` | `0.472656` | Amplifying |
| 2 | 922 / 1024 | `0.900391` | `0.908447` | `0.908447` | Amplifying |
| **3** | **984 / 1024** | **`0.960938`** | **`0.961319`** | **`0.961319`** | **Optimal** |
| 4 | 573 / 1024 | `0.559570` | `0.581704` | `0.581704` | Overshooting |
| 5 | 127 / 1024 | `0.124023` | `0.125492` | `0.125492` | Overshooting |

- **Peak-to-Overshoot Drop**: `-0.8369` (`83.69` percentage points from `r=3` to `r=5`).
- Saved CSV & plots: `results/experiments/overshooting_n4_1011.csv`, `results/charts/overshooting_n4_1011_curve.png`, `results/charts/overshooting_n4_r3_hist.png`, `results/charts/overshooting_n4_r5_hist.png`.

---

## Experiment 4 — Mini-Sudoku Oracle & Solver (`Phase 5 & 6`)

- **Classical Exhaustive Check**: 16 boards checked; exact valid boards = `('0110', '1001')`.
- **9-Qubit Sudoku Oracle Verification**: `quantum_marked_boards = ('0110', '1001')`, `ancillas_uncomputed = True`, $P(\text{anc}=00000) = 1.000000000000$. Logical depth `11`, gates `21`, transpiled depth `50`, transpiled `cx` `36`.

| Iterations ($r$) | `0110` Counts ($P$) | `1001` Counts ($P$) | Combined Measured $P$ | Statevector $P$ | Theory $P$ | Logical Depth | Transpiled Depth (`CX`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 394 (`0.384766`) | 400 (`0.390625`) | `0.775391` | `0.781250` | `0.781250` | 20 | 79 (`50 CX`) |
| **2** | **524 (`0.511719`)** | **450 (`0.439453`)** | **`0.951172`** | **`0.945312`** | **`0.945312`** | **38** | **156 (`100 CX`)** |

- Saved CSV & plots: `results/experiments/mini_sudoku_comparison.csv`, `results/charts/sudoku_r1_hist.png`, `results/charts/sudoku_r2_hist.png`, `results/charts/sudoku_board_0110_r2.png`, `results/charts/sudoku_board_1001_r2.png`.

---

## Experiment 5 — Classical vs. Quantum Benchmarking (`Phase 7`)

**Configuration**: `n = 2..6`, `shots = 1024`, `seed = 42`.

| $n$ | $N$ | Classical Avg | Classical Worst | Grover Queries | Shots | Target $P$ | Depth (Transpiled) | `CX` Gates | Classical Time (ms) | Quantum Sim Time (ms) | Speedup vs Avg |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2 | 4 | 2.5 | 4 | 1 | 1024 | `1.000000` | 10 (8) | 2 | 0.0379 | 37.8524 | `2.50×` |
| 3 | 8 | 4.5 | 8 | 2 | 1024 | `0.951172` | 26 (50) | 24 | 0.0839 | 20.4530 | `2.25×` |
| 4 | 16 | 8.5 | 16 | 3 | 1024 | `0.964844` | 32 (161) | 84 | 0.0389 | 48.9094 | `2.83×` |
| 5 | 32 | 16.5 | 32 | 4 | 1024 | `0.998047` | 50 (522) | 288 | 0.0599 | 93.1348 | `4.13×` |
| 6 | 64 | 32.5 | 64 | 6 | 1024 | `0.996094` | 74 (1226) | 984 | 0.0887 | 129.9558 | `5.42×` |

- Saved CSV & charts: `results/benchmark_results.csv`, `results/charts/benchmark_classical_vs_quantum_queries.png`, `results/charts/benchmark_circuit_scaling.png`.

---

## Experiment 6 — Qiskit Aer Noise Simulation (`Phase 8`)

**Reference Comparison (`two_qubit_error = 0.02` on transpiled `cx`, `shots = 1024`, `seed = 42`)**:

| Circuit | Qubits | Transpiled Depth (`CX`) | Ideal Valid $P$ | Noisy Valid $P$ | Probability Drop | TVD | Noise Applied |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Simple Grover (`n=4, r=3`) | 4 | 161 (`84 CX`) | `0.961914` | `0.283203` | `0.678711` | `0.678711` | `True` |
| Mini-Sudoku (`9q, r=2`) | 9 | 156 (`100 CX`) | `0.944336` | `0.305664` | `0.638672` | `0.638672` | `True` |

**Two-Qubit Depolarizing Sweep (`0.0%` to `5.0%`)**:

| Two-Qubit Error | Grover Valid $P$ (`84 CX`) | Mini-Sudoku Valid $P$ (`100 CX`) |
| :--- | :--- | :--- |
| `0.000` (0.0%) | `0.973633` | `0.960938` |
| `0.005` (0.5%) | `0.697266` | `0.694336` |
| `0.010` (1.0%) | `0.532227` | `0.506836` |
| `0.020` (2.0%) | `0.283203` | `0.305664` |
| `0.030` (3.0%) | `0.166016` | `0.187500` |
| `0.050` (5.0%) | `0.077148` | `0.114258` |

- Saved CSVs & charts: `results/experiments/noise_comparison.csv`, `results/experiments/noise_sweep.csv`, `results/charts/noise_grover_ideal_vs_noisy.png`, `results/charts/noise_sudoku_ideal_vs_noisy.png`, `results/charts/noise_depolarizing_sweep.png`.

---

## Circuit Diagrams & UI Screenshots

- **Circuit Diagrams**: `results/charts/circuit_oracle_1011.png`, `circuit_diffuser_4q.png`, `circuit_grover_4q_r3.png`, `circuit_sudoku_oracle_9q.png`, `circuit_sudoku_solver_r2.png`
- **Live UI Screenshots**: `results/charts/screenshots/01_overview_dashboard.png` through `06_mobile_responsive_drawer.png`
