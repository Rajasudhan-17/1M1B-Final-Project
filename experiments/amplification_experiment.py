"""Amplitude amplification sweep experiment across Grover iteration counts."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd

from config import CHARTS_DIR, DEFAULT_QUBITS, DEFAULT_SEED, DEFAULT_SHOTS, DEFAULT_TARGET, EXPERIMENTS_DIR
from quantum.diffuser import create_diffuser
from quantum.grover_engine import GroverExecutionResult, run_grover
from quantum.iteration_optimizer import calculate_optimal_iterations, theoretical_success_probability
from quantum.phase_oracle import create_multi_target_oracle
from quantum.search_space import validate_qubit_count, validate_targets
from visualization.charts import plot_iteration_vs_probability_mpl
from visualization.histograms import plot_measurement_histogram_mpl


AMPLITUDE_AMPLIFICATION_EXPLANATION = (
    "Amplitude amplification iteratively rotates the uniform superposition state |s> inside the "
    "two-dimensional plane spanned by marked and unmarked states. Each Grover iteration consists "
    "of a phase flip on marked states followed by inversion about the mean, increasing the "
    "target amplitude by roughly 2/sqrt(N) per early step until the probability nears 100%."
)


def run_amplification_sweep(
    n: int = DEFAULT_QUBITS,
    targets: str | Sequence[str] = DEFAULT_TARGET,
    iterations: Sequence[int] = (1, 2, 3, 4, 5),
    shots: int = DEFAULT_SHOTS,
    *,
    seed: int | None = DEFAULT_SEED,
    include_initial_baseline: bool = True,
    save_outputs: bool = False,
    output_prefix: str | None = None,
) -> dict[str, Any]:
    """Execute actual Grover circuits separately for each iteration count in ``iterations``.

    Args:
        n: Number of search qubits.
        targets: Target bitstring or list of target bitstrings.
        iterations: Iteration counts to execute (default ``(1, 2, 3, 4, 5)``).
        shots: Measurement shots per circuit execution.
        seed: Optional sampler seed for reproducibility.
        include_initial_baseline: Whether to also run ``iterations=0`` (before amplification).
        save_outputs: If True, write CSV data and PNG charts to ``results/``.
        output_prefix: Optional filename prefix for saved outputs.
    """
    validate_qubit_count(n)
    validated_targets = validate_targets(targets, n)
    iter_list = sorted({int(k) for k in iterations})
    if any(k < 0 for k in iter_list):
        raise ValueError("All iteration counts must be >= 0.")
    if not iter_list:
        raise ValueError("At least one iteration count must be provided.")

    N = 1 << n
    M = len(validated_targets)
    optimal = calculate_optimal_iterations(N, M)

    oracle = create_multi_target_oracle(validated_targets, n=n)
    diffuser = create_diffuser(n)

    baseline_result: GroverExecutionResult | None = None
    if include_initial_baseline and 0 not in iter_list:
        baseline_result = run_grover(
            oracle,
            diffuser,
            n,
            iterations=0,
            shots=shots,
            target_states=validated_targets,
            seed=seed,
        )

    runs: dict[int, GroverExecutionResult] = {}
    rows: list[dict[str, Any]] = []

    for r in iter_list:
        res = run_grover(
            oracle,
            diffuser,
            n,
            iterations=r,
            shots=shots,
            target_states=validated_targets,
            seed=None if seed is None else seed + r,
        )
        runs[r] = res
        if r == 0:
            baseline_result = res

        theory_p = theoretical_success_probability(N, M, r)
        if r == 0:
            phase = "initial"
        elif r < optimal.recommended_iterations:
            phase = "amplifying"
        elif r == optimal.recommended_iterations:
            phase = "optimal"
        else:
            phase = "overshooting"

        target_counts = sum(res.counts.get(t, 0) for t in validated_targets)
        rows.append(
            {
                "num_qubits": n,
                "search_space_size": N,
                "num_marked": M,
                "targets": ",".join(validated_targets),
                "iterations": r,
                "oracle_queries": r,
                "shots": shots,
                "target_counts": target_counts,
                "measured_probability": res.target_probability,
                "statevector_probability": res.statevector_target_probability,
                "theoretical_probability": theory_p,
                "measurement_error": res.target_probability - theory_p,
                "most_frequent_state": res.most_frequent_state,
                "circuit_depth": res.metrics["depth"],
                "gate_count": res.metrics["gate_count"],
                "transpiled_depth": res.metrics["transpiled_depth"],
                "transpiled_cx_count": res.metrics["transpiled_cx_count"],
                "phase": phase,
            }
        )

    df = pd.DataFrame(rows)
    saved_files: list[str] = []

    if save_outputs:
        prefix = output_prefix or f"amplification_n{n}_{'_'.join(validated_targets)}"
        EXPERIMENTS_DIR.mkdir(parents=True, exist_ok=True)
        CHARTS_DIR.mkdir(parents=True, exist_ok=True)

        csv_path = EXPERIMENTS_DIR / f"{prefix}.csv"
        df.to_csv(csv_path, index=False)
        saved_files.append(str(csv_path))

        curve_path = CHARTS_DIR / f"{prefix}_curve.png"
        fig = plot_iteration_vs_probability_mpl(
            df,
            optimal.recommended_iterations,
            title=f"Grover Amplification ({n} qubits, target={','.join(validated_targets)})",
            save_path=curve_path,
        )
        import matplotlib.pyplot as plt
        plt.close(fig)
        saved_files.append(str(curve_path))

        opt_r = optimal.recommended_iterations
        if opt_r in runs:
            hist_path = CHARTS_DIR / f"{prefix}_r{opt_r}_hist.png"
            hfig = plot_measurement_histogram_mpl(
                runs[opt_r].probabilities,
                validated_targets,
                title=f"Grover Measurement Distribution (n={n}, r={opt_r}, shots={shots})",
                save_path=hist_path,
            )
            plt.close(hfig)
            saved_files.append(str(hist_path))

    return {
        "num_qubits": n,
        "search_space_size": N,
        "targets": validated_targets,
        "optimal": optimal,
        "baseline": baseline_result,
        "runs": runs,
        "summary_df": df,
        "saved_files": saved_files,
        "explanation": AMPLITUDE_AMPLIFICATION_EXPLANATION,
    }
