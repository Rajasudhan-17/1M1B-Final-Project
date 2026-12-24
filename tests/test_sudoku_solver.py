"""Phase 6 tests: Mini-Sudoku Grover solver (1 vs 2 iterations) and board visualizers."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt

from experiments.sudoku_experiment import compare_sudoku_iterations, solve_mini_sudoku
from quantum.iteration_optimizer import theoretical_success_probability
from visualization.sudoku_visualizer import (
    format_sudoku_grid_text,
    plot_sudoku_board_mpl,
    plot_sudoku_board_plotly,
    render_sudoku_board_html,
)


def test_solve_mini_sudoku_default_2_iterations() -> None:
    res = solve_mini_sudoku(shots=1024, iterations=2, seed=42)

    assert res["iterations"] == 2
    assert res["optimal_iterations"] == 2
    assert res["valid_boards"] == ("0110", "1001")
    assert res["combined_valid_probability"] > 0.88
    assert res["probability_0110"] > 0.35
    assert res["probability_1001"] > 0.35
    assert res["statevector_valid_probability"] is not None
    assert math.isclose(
        res["statevector_valid_probability"],
        theoretical_success_probability(16, 2, 2),
        abs_tol=1e-9,
    )

    # Top 2 most probable states must be the two classically valid boards
    top_two = {row["board"] for row in res["board_table"][:2]}
    assert top_two == {"0110", "1001"}


def test_compare_sudoku_1_vs_2_iterations(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("experiments.sudoku_experiment.EXPERIMENTS_DIR", tmp_path / "exp")
    monkeypatch.setattr("experiments.sudoku_experiment.CHARTS_DIR", tmp_path / "charts")

    comp = compare_sudoku_iterations(shots=1024, iteration_counts=(1, 2), seed=42, save_outputs=True)
    df = comp["comparison_df"]

    assert list(df["iterations"]) == [1, 2]
    p1 = float(df.loc[df["iterations"] == 1, "statevector_valid_probability"].iloc[0])
    p2 = float(df.loc[df["iterations"] == 2, "statevector_valid_probability"].iloc[0])
    assert math.isclose(p1, 0.78125, abs_tol=1e-9)
    assert math.isclose(p2, 0.9453125, abs_tol=1e-9)
    assert p2 > p1
    assert len(comp["saved_files"]) >= 5
    for p in comp["saved_files"]:
        assert Path(p).exists()


def test_sudoku_visualizers() -> None:
    txt = format_sudoku_grid_text("0110")
    assert "VALID" in txt
    assert "0 | 1" in txt

    fig_mpl = plot_sudoku_board_mpl("1001", probability=0.47)
    assert fig_mpl is not None
    plt.close(fig_mpl)

    fig_plotly = plot_sudoku_board_plotly("0110", probability=0.47)
    assert len(fig_plotly.data) == 1

    html = render_sudoku_board_html("0110", probability=0.47)
    assert "VALID SOLUTION" in html
