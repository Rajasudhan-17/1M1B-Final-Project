"""End-to-end benchmarking service comparing actual classical and Grover runs."""

from __future__ import annotations

import time
from typing import Any, Sequence

import matplotlib.pyplot as plt
import pandas as pd

from benchmarks.classical_search import classical_linear_search, classical_query_bounds
from benchmarks.complexity_analysis import COMPLEXITY_EXPLANATION
from benchmarks.quantum_search import benchmark_quantum_grover
from config import CHARTS_DIR, DEFAULT_SEED, DEFAULT_SHOTS, RESULTS_DIR
from quantum.search_space import generate_bitstrings
from visualization.charts import (
    plot_circuit_metrics_scaling_mpl,
    plot_classical_vs_quantum_queries_mpl,
)


def run_benchmark_suite(
    qubit_counts: Sequence[int] = (2, 3, 4, 5, 6),
    *,
    shots: int = DEFAULT_SHOTS,
    seed: int | None = DEFAULT_SEED,
    save_outputs: bool = True,
) -> dict[str, Any]:
    """Benchmark classical unstructured search and Grover quantum search across qubit sizes.

    Runs actual classical linear search (shuffled with ``seed``) and actual Qiskit Grover
    circuits on ``StatevectorSampler`` for each qubit count in ``qubit_counts``.
    """
    rows: list[dict[str, Any]] = []
    quantum_details: dict[int, dict[str, Any]] = {}

    for n in qubit_counts:
        target = "1011" if n == 4 else "0" * (n - 1) + "1"
        bitstrings = generate_bitstrings(n)
        bounds = classical_query_bounds(len(bitstrings), 1)

        t_c0 = time.perf_counter()
        c_res = classical_linear_search(bitstrings, target, shuffle=True, seed=seed)
        c_time_ms = (time.perf_counter() - t_c0) * 1000.0

        q_res = benchmark_quantum_grover(
            n,
            target,
            shots=shots,
            seed=None if seed is None else seed + n,
        )
        quantum_details[n] = q_res

        q_queries = int(q_res["quantum_oracle_queries"])
        c_avg = float(bounds["average_queries"])
        c_worst = int(bounds["worst_case_queries"])

        rows.append(
            {
                "num_qubits": n,
                "search_space_size": len(bitstrings),
                "num_marked": 1,
                "target": target,
                "classical_avg_queries": c_avg,
                "classical_worst_queries": c_worst,
                "classical_sample_queries": c_res.queries_used,
                "classical_time_ms": c_time_ms,
                "grover_iterations": q_res["grover_iterations"],
                "quantum_oracle_queries": q_queries,
                "measurement_shots": shots,
                "target_probability": q_res["target_probability"],
                "statevector_probability": q_res["statevector_probability"],
                "circuit_depth": q_res["circuit_depth"],
                "gate_count": q_res["gate_count"],
                "transpiled_depth": q_res["transpiled_depth"],
                "transpiled_cx_count": q_res["transpiled_cx_count"],
                "quantum_simulation_time_ms": q_res["quantum_simulation_time_ms"],
                "query_speedup_vs_avg": c_avg / q_queries if q_queries > 0 else 1.0,
                "query_speedup_vs_worst": c_worst / q_queries if q_queries > 0 else 1.0,
            }
        )

    df = pd.DataFrame(rows)
    saved_files: list[str] = []

    if save_outputs:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        CHARTS_DIR.mkdir(parents=True, exist_ok=True)

        csv_path = RESULTS_DIR / "benchmark_results.csv"
        df.to_csv(csv_path, index=False)
        saved_files.append(str(csv_path))

        q_chart_path = CHARTS_DIR / "benchmark_classical_vs_quantum_queries.png"
        fig1 = plot_classical_vs_quantum_queries_mpl(df, save_path=q_chart_path)
        plt.close(fig1)
        saved_files.append(str(q_chart_path))

        m_chart_path = CHARTS_DIR / "benchmark_circuit_scaling.png"
        fig2 = plot_circuit_metrics_scaling_mpl(df, save_path=m_chart_path)
        plt.close(fig2)
        saved_files.append(str(m_chart_path))

    return {
        "benchmark_df": df,
        "quantum_details": quantum_details,
        "saved_files": saved_files,
        "explanation": COMPLEXITY_EXPLANATION,
    }
