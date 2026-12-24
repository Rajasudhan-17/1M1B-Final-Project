"""Amplitude overshooting experiment demonstrating geometric over-rotation."""

from __future__ import annotations

from typing import Any, Sequence

import matplotlib.pyplot as plt

from config import CHARTS_DIR, DEFAULT_QUBITS, DEFAULT_SEED, DEFAULT_SHOTS, DEFAULT_TARGET, EXPERIMENTS_DIR
from experiments.amplification_experiment import run_amplification_sweep
from visualization.charts import plot_iteration_vs_probability_mpl
from visualization.histograms import plot_measurement_histogram_mpl


OVERSHOOTING_EXPLANATION = (
    "Grover's algorithm performs a rotation in a 2D state subspace, not a monotonic climb. "
    "Each iteration rotates the statevector by 2*theta toward the marked subspace. Once "
    "(2r + 1)*theta passes pi/2 (90 degrees), extra iterations rotate past the target state "
    "back toward unmarked states—reducing measurement probability. For n=4, M=1, probability "
    "peaks at r=3 (~96.13% theoretically) and drops sharply at r=4 (~58.17%) and r=5 (~12.39%)."
)


def run_overshooting_experiment(
    n: int = DEFAULT_QUBITS,
    targets: str | Sequence[str] = DEFAULT_TARGET,
    iterations: Sequence[int] = (1, 2, 3, 4, 5),
    shots: int = DEFAULT_SHOTS,
    *,
    seed: int | None = DEFAULT_SEED,
    save_outputs: bool = True,
) -> dict[str, Any]:
    """Run an amplification sweep specifically analyzing peak vs. post-peak overshooting."""
    sweep = run_amplification_sweep(
        n=n,
        targets=targets,
        iterations=iterations,
        shots=shots,
        seed=seed,
        include_initial_baseline=True,
        save_outputs=False,
    )
    df = sweep["summary_df"]
    optimal_r = sweep["optimal"].recommended_iterations

    peak_row = df.loc[df["measured_probability"].idxmax()]
    overshoot_rows = df[df["iterations"] > optimal_r]

    peak_prob = float(peak_row["measured_probability"])
    worst_overshoot_prob = float(overshoot_rows["measured_probability"].min()) if not overshoot_rows.empty else peak_prob
    probability_drop = peak_prob - worst_overshoot_prob

    saved_files: list[str] = []
    if save_outputs:
        EXPERIMENTS_DIR.mkdir(parents=True, exist_ok=True)
        CHARTS_DIR.mkdir(parents=True, exist_ok=True)

        csv_path = EXPERIMENTS_DIR / f"overshooting_n{n}_{'_'.join(sweep['targets'])}.csv"
        df.to_csv(csv_path, index=False)
        saved_files.append(str(csv_path))

        curve_path = CHARTS_DIR / f"overshooting_n{n}_{'_'.join(sweep['targets'])}_curve.png"
        fig = plot_iteration_vs_probability_mpl(
            df,
            optimal_r,
            title=f"Grover Amplification & Overshooting (n={n}, target={','.join(sweep['targets'])})",
            save_path=curve_path,
        )
        plt.close(fig)
        saved_files.append(str(curve_path))

        # Also save histograms at optimal iteration and final overshooting iteration for comparison
        for r in [optimal_r, int(df["iterations"].max())]:
            if r in sweep["runs"]:
                h_path = CHARTS_DIR / f"overshooting_n{n}_r{r}_hist.png"
                hfig = plot_measurement_histogram_mpl(
                    sweep["runs"][r].probabilities,
                    sweep["targets"],
                    title=f"Distribution at r={r} ({'Optimal' if r == optimal_r else 'Overshooting'}, shots={shots})",
                    save_path=h_path,
                )
                plt.close(hfig)
                saved_files.append(str(h_path))

    return {
        **sweep,
        "peak_iteration_measured": int(peak_row["iterations"]),
        "peak_probability_measured": peak_prob,
        "overshoot_iterations": [int(x) for x in overshoot_rows["iterations"].tolist()],
        "min_overshoot_probability_measured": worst_overshoot_prob,
        "probability_drop_due_to_overshooting": float(probability_drop),
        "saved_files": saved_files,
        "overshooting_explanation": OVERSHOOTING_EXPLANATION,
    }
