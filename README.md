# QUANTUM SEARCH LAB — Grover's Search Algorithm & Mini-Sudoku

**Project 17 · Quantum Search & Optimization Laboratory**

An interactive, full-stack quantum computing laboratory demonstrating **Grover's Search Algorithm**, reusable **quantum phase oracles**, **inversion-about-the-mean diffusion**, **optimal iteration calculation**, **amplitude amplification and overshooting**, a **9-qubit 2×2 binary Mini-Sudoku constraint solver**, **classical-vs-quantum query benchmarking**, and **Qiskit Aer noise simulation**.

All metrics, histograms, statevectors, and circuit diagrams are generated dynamically from real **Qiskit 2.6.3** and **Qiskit Aer 0.18.4** circuits—no mocked measurements or hardcoded simulation outputs.

---

## Verified Technology Stack

| Layer | Technology | Verified Version |
| :--- | :--- | :--- |
| Quantum SDK | Qiskit (`Statevector`, `StatevectorSampler`, `transpile`) | `2.6.3` |
| Noise Simulator | Qiskit Aer (`AerSimulator`, `NoiseModel`, `depolarizing_error`) | `0.18.4` |
| Numerical & Data | Python `3.12.10`, NumPy `2.5.5`, Pandas `3.1.2` | — |
| Circuit & Static Plots | Matplotlib `3.11.2`, `pylatexenc` `2.11`, Plotly `7.2.0` | — |
| Backend API | FastAPI `0.168.4`, Uvicorn `0.58.0` | — |
| Interactive UI | React `19`, TypeScript `5.7`, Vite `6`, Tailwind CSS `4`, Framer Motion `12`, Recharts `2` | — |
| Testing | Pytest `9.2.0`, `httpx` `0.29.0` | — |

---

## Project Structure

```text
1M1B-Sudhan/
├── app.py                        # Unified FastAPI + built React SPA launcher (port 8000)
├── config.py                     # Search space bounds, defaults, and directory paths
├── requirements.txt              # Python dependencies
├── api/
│   └── server.py                 # FastAPI REST endpoints + SPA static serving
├── quantum/
│   ├── search_space.py           # Dynamic 2^n space generator, target validation, H^n setup
│   ├── phase_oracle.py           # Target & multi-target phase oracles + Statevector check
│   ├── diffuser.py               # Inversion-about-the-mean operator + unitary verification
│   ├── grover_engine.py          # Modular Grover search engine (supports ancillas)
│   ├── iteration_optimizer.py    # Optimal iteration formula & theoretical P(k) curves
│   ├── sudoku_oracle.py          # Classical 2x2 checker + 9-qubit XOR constraint oracle
│   └── circuit_metrics.py        # Logical & transpiled (u, cx) depth and gate metrics
├── simulators/
│   ├── ideal_simulator.py        # Statevector & Qiskit 2.x StatevectorSampler wrappers
│   ├── noisy_simulator.py        # Qiskit Aer depolarizing & readout noise simulator
│   └── simulator_service.py      # Side-by-side ideal vs. noisy evaluation & TVD
├── benchmarks/
│   ├── classical_search.py       # Sequential classical search baseline & query bounds
│   ├── quantum_search.py         # Timed Grover circuit benchmark
│   ├── complexity_analysis.py    # O(N) vs. O(sqrt(N)) scaling formulas
│   └── benchmark_service.py      # Suite runner & CSV exporter
├── experiments/
│   ├── amplification_experiment.py
│   ├── overshooting_experiment.py
│   ├── sudoku_experiment.py
│   └── noise_experiment.py
├── visualization/
│   ├── charts.py                 # Plotly & Matplotlib charts
│   ├── histograms.py             # Measurement distribution histograms
│   ├── circuit_viewer.py         # Matplotlib dark-mode & Unicode circuit renderers
│   └── sudoku_visualizer.py      # 2x2 Sudoku grid cards (Matplotlib, Plotly, HTML, text)
├── frontend/                     # React + TypeScript + Framer Motion SPA (10 pages)
├── tests/                        # 50 automated unit, integration, and API tests
├── results/                      # Saved CSV logs, circuit diagrams, charts, UI screenshots
└── docs/                         # Concepts, implementation guide, experiment log, report, slides
```

---

## Installation Instructions (Fresh Environment)

### 1. Python Backend Environment

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. React + TypeScript Frontend Build

```powershell
cd frontend
npm install
npm run build
cd ..
```

---

## Execution Instructions

### Option A — Launch the Full Interactive Web Application

```powershell
.\.venv\Scripts\python.exe app.py
```

Open `http://127.0.0.1:8000` in your browser. If port `8000` is occupied on your machine, specify another port with Uvicorn:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.server:app --host 127.0.0.1 --port 8017
```

**Frontend Development Mode (Hot Reload):**

```powershell
# Terminal 1: FastAPI backend on port 8000
.\.venv\Scripts\python.exe app.py

# Terminal 2: Vite dev server on port 5173 (proxies /api -> 127.0.0.1:8000)
cd frontend
npm run dev
```

### Option B — Run Individual Quantum Experiments via CLI

```powershell
.\.venv\Scripts\python.exe -c "from experiments.overshooting_experiment import run_overshooting_experiment; print(run_overshooting_experiment()['summary_df'])"
.\.venv\Scripts\python.exe -c "from experiments.sudoku_experiment import compare_sudoku_iterations; print(compare_sudoku_iterations()['comparison_df'])"
.\.venv\Scripts\python.exe -c "from benchmarks.benchmark_service import run_benchmark_suite; print(run_benchmark_suite()['benchmark_df'])"
.\.venv\Scripts\python.exe -c "from experiments.noise_experiment import run_noise_comparison_experiment; print(run_noise_comparison_experiment()['comparison_df'])"
```

### Option C — Run the Automated Test Suite

```powershell
.\.venv\Scripts\pytest.exe -v
```

All **50 tests** across 11 test modules verify search-space generation, bit-ordering, phase oracle marking, exact diffuser unitaries, Grover amplification, Mini-Sudoku uncomputation, classical vs. quantum benchmarks, Aer noise degradation, and FastAPI/SPA endpoints.

---

## Documentation & Results Index

- [Quantum Concepts Guide](docs/quantum_concepts.md)
- [Architecture & Implementation Guide](docs/implementation_guide.md)
- [Experiment Log (Observed Results)](docs/experiment_log.md)
- [Academic Internship Project Report](docs/project_report.md)
- [12-Section Internship Presentation Outline](docs/presentation_outline.md)
- Saved Data & Figures: `results/benchmark_results.csv`, `results/experiments/`, `results/charts/`
