"""Noise experiment comparing ideal vs. Aer noisy simulation on Grover and Mini-Sudoku."""

from __future__ import annotations

from typing import Any, Sequence

import matplotlib.pyplot as plt
import pandas as pd

from config import (
    CHARTS_DIR,
    DEFAULT_SEED,
    DEFAULT_SHOTS,
    DEFAULT_TWO_QUBIT_DEPOLARIZING_ERROR,
    EXPERIMENTS_DIR,
    SUDOKU_VALID_STATES,
)
from quantum.diffuser import create_diffuser
from quantum.grover_engine import build_grover_circuit
from quantum.phase_oracle import create_target_oracle
from quantum.sudoku_oracle import create_sudoku_oracle
from simulators.simulator_service import run_ideal_vs_noisy
from visualization.charts import plot_ideal_vs_noisy_mpl, plot_noise_sweep_mpl


NOISE_DEGRADATION_EXPLANATION = (
    "Why Noise Erodes Grover's Amplification Advantage: "
    "Grover's algorithm depends on delicate constructive and destructive phase interference across "
    "multiple iterations. Multi-controlled gates (like C^3Z in 4-qubit Grover and C^4X in the "
    "Mini-Sudoku oracle) decompose into dozens of two-qubit CX gates—84 CX gates for 3 iterations "
    "of 4-qubit Grover and 100 CX gates for 2 iterations of Mini-Sudoku. Under a 2% two-qubit "
    "depolarizing error, each CX gate has a chance of scrambling the quantum state toward a "
    "maximally mixed uniform distribution, rapidly washing out amplification as circuit depth grows."
)


def run_noise_comparison_experiment(
    *,
    two_qubit_error: float = DEFAULT_TWO_QUBIT_DEPOLARIZING_ERROR,
    single_qubit_error: float = 0.0,
    readout_error: float = 0.0,
    error_sweep: Sequence[float] = (0.0, 0.005, 0.01, 0.02, 0.03, 0.05),
    shots: int = DEFAULT_SHOTS,
    seed: int | None = DEFAULT_SEED,
    save_outputs: bool = True,
) -> dict[str, Any]:
    """Run ideal vs. noisy comparisons for simple Grover and Mini-Sudoku, plus an error sweep."""
    grover_qc = build_grover_circuit(
        create_target_oracle("1011"),
        create_diffuser(4),
        n=4,
        iterations=3,
        measure=True,
    )
    sudoku_qc = build_grover_circuit(
        create_sudoku_oracle(prepare_output_ancilla=True),
        create_diffuser(4),
        n=4,
        iterations=2,
        measure=True,
    )

    grover_comp = run_ideal_vs_noisy(
        grover_qc,
        num_search_qubits=4,
        target_states=("1011",),
        two_qubit_error=two_qubit_error,
        single_qubit_error=single_qubit_error,
        readout_error=readout_error,
        shots=shots,
        seed=seed,
    )
    sudoku_comp = run_ideal_vs_noisy(
        sudoku_qc,
        num_search_qubits=4,
        target_states=SUDOKU_VALID_STATES,
        two_qubit_error=two_qubit_error,
        single_qubit_error=single_qubit_error,
        readout_error=readout_error,
        shots=shots,
        seed=seed,
    )

    comparison_df = pd.DataFrame(
        [
            {
                "circuit_label": "Simple Grover (n=4, r=3, target=1011)",
                "total_qubits": grover_comp["total_qubits"],
                "logical_depth": grover_comp["logical_metrics"]["depth"],
                "transpiled_depth": grover_comp["transpiled_depth"],
                "transpiled_cx_count": grover_comp["transpiled_cx_count"],
                "two_qubit_error": two_qubit_error,
                "ideal_valid_prob": grover_comp["ideal_target_probability"],
                "noisy_valid_prob": grover_comp["noisy_target_probability"],
                "probability_drop": grover_comp["probability_degradation"],
                "tvd": grover_comp["total_variation_distance"],
                "top_ideal_state": grover_comp["top_ideal_states"][0][0],
                "top_noisy_state": grover_comp["top_noisy_states"][0][0],
                "noise_applied": grover_comp["noise_applied_to_circuit"],
            },
            {
                "circuit_label": "Mini-Sudoku (9 qubits, r=2, valid=0110/1001)",
                "total_qubits": sudoku_comp["total_qubits"],
                "logical_depth": sudoku_comp["logical_metrics"]["depth"],
                "transpiled_depth": sudoku_comp["transpiled_depth"],
                "transpiled_cx_count": sudoku_comp["transpiled_cx_count"],
                "two_qubit_error": two_qubit_error,
                "ideal_valid_prob": sudoku_comp["ideal_target_probability"],
                "noisy_valid_prob": sudoku_comp["noisy_target_probability"],
                "probability_drop": sudoku_comp["probability_degradation"],
                "tvd": sudoku_comp["total_variation_distance"],
                "top_ideal_state": sudoku_comp["top_ideal_states"][0][0],
                "top_noisy_state": sudoku_comp["top_noisy_states"][0][0],
                "noise_applied": sudoku_comp["noise_applied_to_circuit"],
            },
        ]
    )

    sweep_rows: list[dict[str, Any]] = []
    for p2 in error_sweep:
        g_step = run_ideal_vs_noisy(
            grover_qc,
            num_search_qubits=4,
            target_states=("1011",),
            two_qubit_error=float(p2),
            single_qubit_error=single_qubit_error,
            readout_error=readout_error,
            shots=shots,
            seed=seed,
        )
        s_step = run_ideal_vs_noisy(
            sudoku_qc,
            num_search_qubits=4,
            target_states=SUDOKU_VALID_STATES,
            two_qubit_error=float(p2),
            single_qubit_error=single_qubit_error,
            readout_error=readout_error,
            shots=shots,
            seed=seed,
        )
        sweep_rows.append(
            {
                "two_qubit_error": float(p2),
                "grover_valid_prob": g_step["noisy_target_probability"],
                "sudoku_valid_prob": s_step["noisy_target_probability"],
                "grover_cx_count": g_step["transpiled_cx_count"],
                "sudoku_cx_count": s_step["transpiled_cx_count"],
            }
        )
    sweep_df = pd.DataFrame(sweep_rows)

    saved_files: list[str] = []
    if save_outputs:
        EXPERIMENTS_DIR.mkdir(parents=True, exist_ok=True)
        CHARTS_DIR.mkdir(parents=True, exist_ok=True)

        comp_csv = EXPERIMENTS_DIR / "noise_comparison.csv"
        comparison_df.to_csv(comp_csv, index=False)
        saved_files.append(str(comp_csv))

        sweep_csv = EXPERIMENTS_DIR / "noise_sweep.csv"
        sweep_df.to_csv(sweep_csv, index=False)
        saved_files.append(str(sweep_csv))

        g_fig_path = CHARTS_DIR / "noise_grover_ideal_vs_noisy.png"
        g_fig = plot_ideal_vs_noisy_mpl(
            grover_comp["ideal_probabilities"],
            grover_comp["noisy_probabilities"],
            ("1011",),
            title=f"Simple Grover (n=4, r=3): Ideal vs. {two_qubit_error:.1%} CX Depolarizing Noise",
            save_path=g_fig_path,
        )
        plt.close(g_fig)
        saved_files.append(str(g_fig_path))

        s_fig_path = CHARTS_DIR / "noise_sudoku_ideal_vs_noisy.png"
        s_fig = plot_ideal_vs_noisy_mpl(
            sudoku_comp["ideal_probabilities"],
            sudoku_comp["noisy_probabilities"],
            SUDOKU_VALID_STATES,
            title=f"Mini-Sudoku (r=2): Ideal vs. {two_qubit_error:.1%} CX Depolarizing Noise",
            save_path=s_fig_path,
        )
        plt.close(s_fig)
        saved_files.append(str(s_fig_path))

        sw_fig_path = CHARTS_DIR / "noise_depolarizing_sweep.png"
        sw_fig = plot_noise_sweep_mpl(sweep_df, save_path=sw_fig_path)
        plt.close(sw_fig)
        saved_files.append(str(sw_fig_path))

    return {
        "grover_comparison": grover_comp,
        "sudoku_comparison": sudoku_comp,
        "comparison_df": comparison_df,
        "sweep_df": sweep_df,
        "saved_files": saved_files,
        "explanation": NOISE_DEGRADATION_EXPLANATION,
    }
