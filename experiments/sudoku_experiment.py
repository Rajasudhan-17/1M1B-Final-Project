"""Complete 2x2 Mini-Sudoku Grover quantum solver and 1-vs-2 iteration comparison."""

from __future__ import annotations

from typing import Any, Sequence

import matplotlib.pyplot as plt
import pandas as pd

from config import (
    CHARTS_DIR,
    DEFAULT_SEED,
    DEFAULT_SHOTS,
    EXPERIMENTS_DIR,
    SUDOKU_DEFAULT_ITERATIONS,
    SUDOKU_NUM_VARS,
)
from quantum.diffuser import create_diffuser
from quantum.grover_engine import GroverExecutionResult, run_grover
from quantum.iteration_optimizer import calculate_optimal_iterations, theoretical_success_probability
from quantum.sudoku_oracle import (
    check_sudoku_board,
    create_sudoku_oracle,
    find_valid_sudoku_boards_classically,
)
from visualization.histograms import plot_measurement_histogram_mpl
from visualization.sudoku_visualizer import plot_sudoku_board_mpl


def solve_mini_sudoku(
    shots: int = DEFAULT_SHOTS,
    iterations: int = SUDOKU_DEFAULT_ITERATIONS,
    *,
    seed: int | None = DEFAULT_SEED,
    save_outputs: bool = False,
) -> dict[str, Any]:
    """Solve the 2x2 binary Mini-Sudoku puzzle using Grover's algorithm.

    Args:
        shots: Number of measurement shots for ``StatevectorSampler``.
        iterations: Number of Grover oracle-diffuser iterations (default ``2``).
        seed: Optional random seed for reproducible sampling.
        save_outputs: If True, save histogram and solved board PNGs to ``results/charts/``.
    """
    classical = find_valid_sudoku_boards_classically()
    valid_boards = classical["valid_boards"]

    oracle = create_sudoku_oracle(prepare_output_ancilla=True)
    diffuser = create_diffuser(SUDOKU_NUM_VARS)
    optimal = calculate_optimal_iterations(1 << SUDOKU_NUM_VARS, len(valid_boards))

    exec_result: GroverExecutionResult = run_grover(
        oracle,
        diffuser,
        SUDOKU_NUM_VARS,
        iterations=iterations,
        shots=shots,
        target_states=valid_boards,
        seed=seed,
    )

    prob_0110 = float(exec_result.probabilities.get("0110", 0.0))
    prob_1001 = float(exec_result.probabilities.get("1001", 0.0))
    combined_valid_prob = float(exec_result.target_probability)
    theory_valid_prob = theoretical_success_probability(
        1 << SUDOKU_NUM_VARS, len(valid_boards), iterations
    )

    ranked_boards = sorted(
        exec_result.probabilities.items(),
        key=lambda item: (-item[1], item[0]),
    )
    board_table = [
        {
            "board": board,
            "counts": exec_result.counts[board],
            "probability": prob,
            "is_valid_classical": check_sudoku_board(board)["is_valid"],
        }
        for board, prob in ranked_boards
    ]

    saved_files: list[str] = []
    if save_outputs:
        CHARTS_DIR.mkdir(parents=True, exist_ok=True)
        hist_path = CHARTS_DIR / f"sudoku_r{iterations}_hist.png"
        hfig = plot_measurement_histogram_mpl(
            exec_result.probabilities,
            valid_boards,
            title=f"Mini-Sudoku Grover Distribution (iterations={iterations}, shots={shots})",
            save_path=hist_path,
        )
        plt.close(hfig)
        saved_files.append(str(hist_path))

        for board in valid_boards:
            bpath = CHARTS_DIR / f"sudoku_board_{board}_r{iterations}.png"
            bfig = plot_sudoku_board_mpl(
                board,
                probability=exec_result.probabilities[board],
                save_path=bpath,
            )
            plt.close(bfig)
            saved_files.append(str(bpath))

    return {
        "iterations": iterations,
        "shots": shots,
        "optimal_iterations": optimal.recommended_iterations,
        "valid_boards": valid_boards,
        "classical_verification": classical,
        "execution": exec_result,
        "combined_valid_probability": combined_valid_prob,
        "statevector_valid_probability": exec_result.statevector_target_probability,
        "theoretical_valid_probability": theory_valid_prob,
        "probability_0110": prob_0110,
        "probability_1001": prob_1001,
        "counts_0110": int(exec_result.counts.get("0110", 0)),
        "counts_1001": int(exec_result.counts.get("1001", 0)),
        "board_table": board_table,
        "saved_files": saved_files,
    }


def compare_sudoku_iterations(
    shots: int = DEFAULT_SHOTS,
    iteration_counts: Sequence[int] = (1, 2),
    *,
    seed: int | None = DEFAULT_SEED,
    save_outputs: bool = True,
) -> dict[str, Any]:
    """Run Mini-Sudoku Grover solver across multiple iteration counts (default 1 vs 2)."""
    runs: dict[int, dict[str, Any]] = {}
    rows: list[dict[str, Any]] = []

    for r in iteration_counts:
        res = solve_mini_sudoku(
            shots=shots,
            iterations=r,
            seed=None if seed is None else seed + r,
            save_outputs=save_outputs,
        )
        runs[r] = res
        rows.append(
            {
                "iterations": r,
                "shots": shots,
                "counts_0110": res["counts_0110"],
                "counts_1001": res["counts_1001"],
                "prob_0110": res["probability_0110"],
                "prob_1001": res["probability_1001"],
                "combined_valid_probability": res["combined_valid_probability"],
                "statevector_valid_probability": res["statevector_valid_probability"],
                "theoretical_valid_probability": res["theoretical_valid_probability"],
                "circuit_depth": res["execution"].metrics["depth"],
                "transpiled_depth": res["execution"].metrics["transpiled_depth"],
                "transpiled_cx_count": res["execution"].metrics["transpiled_cx_count"],
            }
        )

    df = pd.DataFrame(rows)
    saved_files: list[str] = []
    if save_outputs:
        EXPERIMENTS_DIR.mkdir(parents=True, exist_ok=True)
        csv_path = EXPERIMENTS_DIR / "mini_sudoku_comparison.csv"
        df.to_csv(csv_path, index=False)
        saved_files.append(str(csv_path))
        for res in runs.values():
            saved_files.extend(res["saved_files"])

    return {
        "runs": runs,
        "comparison_df": df,
        "saved_files": saved_files,
    }
