"""Phase 4 tests: amplitude amplification sweep, overshooting, and visualization."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt

from experiments.amplification_experiment import run_amplification_sweep
from experiments.overshooting_experiment import run_overshooting_experiment
from visualization.charts import (
    plot_amplitude_comparison_mpl,
    plot_amplitude_comparison_plotly,
    plot_iteration_vs_probability_plotly,
)
from visualization.histograms import plot_measurement_histogram_plotly


def test_amplification_sweep_4qubit_1011() -> None:
    result = run_amplification_sweep(
        n=4,
        targets="1011",
        iterations=(1, 2, 3, 4, 5),
        shots=1024,
        seed=42,
        include_initial_baseline=True,
        save_outputs=False,
    )

    df = result["summary_df"]
    assert list(df["iterations"]) == [1, 2, 3, 4, 5]
    assert result["optimal"].recommended_iterations == 3
    assert result["baseline"] is not None
    assert math.isclose(result["baseline"].statevector_target_probability, 1 / 16, abs_tol=1e-9)

    probs_by_r = dict(zip(df["iterations"], df["statevector_probability"]))
    # Amplification: r=1 < r=2 < r=3
    assert probs_by_r[1] < probs_by_r[2] < probs_by_r[3]
    assert probs_by_r[3] > 0.95
    # Overshooting: r=3 > r=4 > r=5
    assert probs_by_r[4] < probs_by_r[3]
    assert probs_by_r[5] < probs_by_r[4]

    # Plotly charts build cleanly
    fig_curve = plot_iteration_vs_probability_plotly(df, result["optimal"].recommended_iterations)
    assert len(fig_curve.data) == 2

    fig_hist = plot_measurement_histogram_plotly(result["runs"][3].probabilities, ("1011",))
    assert len(fig_hist.data) == 1

    amps = {f"{i:04b}": ( -0.25 if f"{i:04b}" == "1011" else 0.25 ) for i in range(16)}
    fig_amp_plotly = plot_amplitude_comparison_plotly(amps, ("1011",))
    assert len(fig_amp_plotly.data) == 1
    fig_amp_mpl = plot_amplitude_comparison_mpl(amps, ("1011",))
    plt.close(fig_amp_mpl)


def test_overshooting_experiment_saves_artifacts(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("experiments.overshooting_experiment.EXPERIMENTS_DIR", tmp_path / "exp")
    monkeypatch.setattr("experiments.overshooting_experiment.CHARTS_DIR", tmp_path / "charts")

    res = run_overshooting_experiment(
        n=4,
        targets="1011",
        iterations=(1, 2, 3, 4, 5),
        shots=1024,
        seed=42,
        save_outputs=True,
    )

    assert res["peak_iteration_measured"] == 3
    assert res["overshoot_iterations"] == [4, 5]
    assert res["probability_drop_due_to_overshooting"] > 0.70
    assert len(res["saved_files"]) == 4
    for path_str in res["saved_files"]:
        assert Path(path_str).exists()
