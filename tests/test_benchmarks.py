"""Phase 7 tests: classical vs. quantum benchmarking, scaling, and CSV export."""

from __future__ import annotations

from pathlib import Path

from benchmarks.benchmark_service import run_benchmark_suite
from benchmarks.complexity_analysis import analyze_scaling
from benchmarks.quantum_search import benchmark_quantum_grover
from visualization.charts import (
    plot_circuit_metrics_scaling_plotly,
    plot_classical_vs_quantum_queries_plotly,
)


def test_complexity_scaling_analysis() -> None:
    df = analyze_scaling((2, 3, 4, 5, 6), num_marked=1)
    assert list(df["num_qubits"]) == [2, 3, 4, 5, 6]
    assert list(df["search_space_size"]) == [4, 8, 16, 32, 64]
    assert list(df["quantum_oracle_queries"]) == [1, 2, 3, 4, 6]
    assert all(df["query_speedup_vs_worst"] >= 4.0)


def test_quantum_grover_benchmark_separates_queries_and_shots() -> None:
    res = benchmark_quantum_grover(4, "1011", shots=1024, seed=42)
    assert res["grover_iterations"] == 3
    assert res["quantum_oracle_queries"] == 3
    assert res["measurement_shots"] == 1024
    assert res["target_probability"] > 0.90
    assert res["quantum_simulation_time_ms"] > 0.0
    assert res["transpiled_cx_count"] > 0


def test_benchmark_suite_saves_csv_and_charts(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("benchmarks.benchmark_service.RESULTS_DIR", tmp_path / "results")
    monkeypatch.setattr("benchmarks.benchmark_service.CHARTS_DIR", tmp_path / "charts")

    suite = run_benchmark_suite(qubit_counts=(2, 3, 4), shots=512, seed=42, save_outputs=True)
    df = suite["benchmark_df"]

    assert list(df["num_qubits"]) == [2, 3, 4]
    assert list(df["quantum_oracle_queries"]) == [1, 2, 3]
    assert (df["measurement_shots"] == 512).all()
    assert (df["target_probability"] > 0.85).all()
    assert len(suite["saved_files"]) == 3
    for path_str in suite["saved_files"]:
        assert Path(path_str).exists()

    fig1 = plot_classical_vs_quantum_queries_plotly(df)
    fig2 = plot_circuit_metrics_scaling_plotly(df)
    assert len(fig1.data) == 3
    assert len(fig2.data) == 3
