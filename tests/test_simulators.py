"""Phase 8 tests: Qiskit Aer noise model verification, ideal vs. noisy execution, and sweeps."""

from __future__ import annotations

from pathlib import Path

import pytest

from experiments.noise_experiment import run_noise_comparison_experiment
from quantum.diffuser import create_diffuser
from quantum.grover_engine import build_grover_circuit
from quantum.phase_oracle import create_target_oracle
from simulators.noisy_simulator import build_depolarizing_noise_model, run_noisy_aer_simulation
from simulators.simulator_service import run_ideal_vs_noisy
from visualization.charts import plot_ideal_vs_noisy_plotly, plot_noise_sweep_plotly


def test_noise_model_validation_and_application() -> None:
    nm = build_depolarizing_noise_model(two_qubit_error=0.02, single_qubit_error=0.002, readout_error=0.01)
    assert "cx" in nm.noise_instructions

    with pytest.raises(ValueError):
        build_depolarizing_noise_model(two_qubit_error=1.5)
    with pytest.raises(TypeError):
        build_depolarizing_noise_model(two_qubit_error=True)  # type: ignore[arg-type]

    qc = build_grover_circuit(create_target_oracle("1011"), create_diffuser(4), 4, 3)
    noisy = run_noisy_aer_simulation(qc, num_search_qubits=4, two_qubit_error=0.02, shots=512, seed=42)
    assert noisy["noise_applied_to_circuit"] is True
    assert noisy["transpiled_cx_count"] == 84
    assert sum(noisy["counts"].values()) == 512


def test_ideal_vs_noisy_shows_real_degradation() -> None:
    qc = build_grover_circuit(create_target_oracle("1011"), create_diffuser(4), 4, 3)
    comp = run_ideal_vs_noisy(qc, num_search_qubits=4, target_states="1011", two_qubit_error=0.02, shots=1024, seed=42)

    assert comp["noise_applied_to_circuit"] is True
    assert comp["ideal_target_probability"] > 0.90
    assert comp["noisy_target_probability"] < comp["ideal_target_probability"] - 0.30
    assert comp["probability_degradation"] > 0.30
    assert comp["total_variation_distance"] > 0.25


def test_noise_comparison_experiment_and_charts(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("experiments.noise_experiment.EXPERIMENTS_DIR", tmp_path / "exp")
    monkeypatch.setattr("experiments.noise_experiment.CHARTS_DIR", tmp_path / "charts")

    exp = run_noise_comparison_experiment(
        two_qubit_error=0.02,
        error_sweep=(0.0, 0.02, 0.05),
        shots=512,
        seed=42,
        save_outputs=True,
    )

    cdf = exp["comparison_df"]
    assert len(cdf) == 2
    assert bool(cdf["noise_applied"].all()) is True
    assert (cdf["noisy_valid_prob"] < cdf["ideal_valid_prob"]).all()

    sdf = exp["sweep_df"]
    assert list(sdf["two_qubit_error"]) == [0.0, 0.02, 0.05]
    assert sdf["grover_valid_prob"].iloc[0] > sdf["grover_valid_prob"].iloc[1] > sdf["grover_valid_prob"].iloc[2]
    assert sdf["sudoku_valid_prob"].iloc[0] > sdf["sudoku_valid_prob"].iloc[1] > sdf["sudoku_valid_prob"].iloc[2]

    for p in exp["saved_files"]:
        assert Path(p).exists()

    fig1 = plot_ideal_vs_noisy_plotly(
        exp["grover_comparison"]["ideal_probabilities"],
        exp["grover_comparison"]["noisy_probabilities"],
        ("1011",),
    )
    fig2 = plot_noise_sweep_plotly(sdf)
    assert len(fig1.data) == 2
    assert len(fig2.data) == 2
