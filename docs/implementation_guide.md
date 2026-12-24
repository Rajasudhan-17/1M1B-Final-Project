# Architecture & Implementation Guide

## 1. Layered System Architecture

Quantum Search Lab cleanly separates quantum circuit construction, simulation execution, benchmarking, visualization, and web presentation:

1. **Quantum Layer (`quantum/`)**: Pure Qiskit 2.x circuit builders and mathematical/statevector verifiers (`search_space.py`, `phase_oracle.py`, `diffuser.py`, `grover_engine.py`, `iteration_optimizer.py`, `sudoku_oracle.py`, `circuit_metrics.py`).
2. **Simulation Layer (`simulators/`)**:
   - `ideal_simulator.py`: `Statevector.from_instruction` (marginalized over search qubits via `qargs` when ancillas exist) and Qiskit 2.x PUB-based `StatevectorSampler`.
   - `noisy_simulator.py`: Explicit transpilation to `basis_gates=["u", "cx"]` before execution on Qiskit Aer's `AerSimulator(noise_model=...)`.
   - `simulator_service.py`: Unified ideal-vs-noisy comparison computing probability degradation and Total Variation Distance (TVD).
3. **Experiments & Benchmarks (`experiments/`, `benchmarks/`)**: Reproducible experimental runners exporting real CSV tables and high-DPI PNG charts under `results/`.
4. **Visualization (`visualization/`)**: Matplotlib dark-mode circuit diagrams (`Agg` backend for headless compatibility), Plotly/Matplotlib histograms & scaling charts, and 2×2 Sudoku grid renderers.
5. **REST API (`api/server.py`) + React/TypeScript SPA (`frontend/`)**: FastAPI serves `/api/*` endpoints wired to the live Python modules and serves the production Vite React bundle from `frontend/dist/`.

---

## 2. Qiskit SDK 2.x Compatibility Choices

- **Primitives**: Uses `qiskit.primitives.StatevectorSampler` (`sampler.run([qc], shots=shots).result()[0].data.meas.get_counts()`), avoiding removed Qiskit 0.x `execute()` and `BackendSampler` APIs.
- **Multi-Controlled Gates**: `apply_multi_controlled_z` implements $C^{n-1}Z$ cleanly via `Z` ($n=1$), `CZ` ($n=2$), and `H - MCX - H` ($n \ge 3$).
- **Exact Diffuser Global Phase**: `create_diffuser(n)` sets `qc.global_phase = np.pi` after $H^{\otimes n} X^{\otimes n} (C^{n-1}Z) X^{\otimes n} H^{\otimes n}$ so `Operator(diffuser).data` equals $2|s\rangle\langle s| - I$ exactly without adding gates.
- **Noise Transpilation**: `transpile(qc, basis_gates=["u", "cx"], optimization_level=1)` decomposes multi-controlled gates (`MCX`, $C^3Z$, $C^4X$) into native `cx` operations before `AerSimulator` executes the `NoiseModel`, ensuring depolarizing errors affect every decomposed two-qubit gate.

---

## 3. Qiskit Little-Endian Bit-Ordering Convention

Qiskit orders computational basis strings as `"b_{n-1}...b_1 b_0"`, where `b_0` (rightmost character) maps to `qubit[0]` and `b_{n-1}` (leftmost character) maps to `qubit[n-1]`:

- In `create_target_oracle(target_string)`: iterates over `reversed(target_string)` so `X` gates target the exact qubits corresponding to `'0'` bits.
- In `create_sudoku_oracle()`: maps `v0 -> v[3]`, `v1 -> v[2]`, `v2 -> v[1]`, `v3 -> v[0]` so measured bitstrings `"v0v1v2v3"` directly represent top-left, top-right, bottom-left, and bottom-right cells.

---

## 4. FastAPI Endpoints Summary

| Method & Route | Purpose |
| :--- | :--- |
| `GET /api/health` | Returns Qiskit and Qiskit Aer runtime versions |
| `GET /api/overview` | Baseline 4-qubit search space, optimal $r^*$, latest Grover `1011`, and Mini-Sudoku `r=2` summary |
| `POST /api/search-space` | Validates bitstrings and returns $2^n$ search space + uniform superposition check |
| `POST /api/grover/run` | Runs custom `run_grover` circuit and returns counts, probabilities, metrics, and circuit PNG/ASCII |
| `POST /api/amplification/run` | Runs iterations `1..k` + `r=0` baseline + amplitude stages (`initial`, `after_oracle`, `after_diffuser`) |
| `POST /api/sudoku/solve` | Runs 9-qubit Mini-Sudoku Grover solver + 1-vs-2 comparison + classical 16-board verification |
| `POST /api/oracle/inspect` | Verifies target or Mini-Sudoku oracle phase flips & ancilla uncomputation |
| `POST /api/diffuser/inspect` | Verifies $D = 2|s\rangle\langle s| - I$ unitary & inversion-about-mean amplitudes |
| `POST /api/benchmarks/run` | Runs classical vs. quantum benchmark suite (`n=2..6`) and exports CSV |
| `GET /api/benchmarks/download` | Downloads `results/benchmark_results.csv` |
| `POST /api/noise/run` | Runs ideal vs. Aer noisy simulation and depolarizing sweep |
| `POST /api/circuits/inspect` | Renders any circuit diagram (PNG + ASCII + gate operations) |
