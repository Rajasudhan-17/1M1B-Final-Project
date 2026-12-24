"""Phase 3 tests: optimal Grover iteration calculations and theoretical curves."""

from __future__ import annotations

import math
import pytest

from quantum.iteration_optimizer import (
    calculate_optimal_iterations,
    theoretical_probability_curve,
    theoretical_success_probability,
)


def test_optimal_iterations_standard_cases() -> None:
    # N=4, M=1 -> exact 1 iteration -> P=1.0
    res_4_1 = calculate_optimal_iterations(4, 1)
    assert res_4_1.recommended_iterations == 1
    assert math.isclose(res_4_1.expected_success_probability, 1.0, abs_tol=1e-12)
    assert res_4_1.edge_case == "normal"

    # N=16, M=1 -> optimal 3 iterations -> P ~ 0.9613
    res_16_1 = calculate_optimal_iterations(16, 1)
    assert res_16_1.recommended_iterations == 3
    assert math.isclose(res_16_1.expected_success_probability, 0.9613189697265625, abs_tol=1e-9)

    # N=16, M=2 (Mini-Sudoku) -> optimal 2 iterations -> P ~ 0.9453
    res_16_2 = calculate_optimal_iterations(16, 2)
    assert res_16_2.recommended_iterations == 2
    assert math.isclose(res_16_2.expected_success_probability, 0.9453125, abs_tol=1e-9)


def test_optimal_iterations_edge_cases_and_validation() -> None:
    no_marked = calculate_optimal_iterations(16, 0)
    assert no_marked.recommended_iterations == 0
    assert no_marked.expected_success_probability == 0.0
    assert no_marked.edge_case == "no_marked_states"

    all_marked = calculate_optimal_iterations(16, 16)
    assert all_marked.recommended_iterations == 0
    assert all_marked.expected_success_probability == 1.0
    assert all_marked.edge_case == "all_states_marked"

    majority = calculate_optimal_iterations(4, 3)
    assert majority.edge_case == "majority_marked"
    assert majority.recommended_iterations == 0

    with pytest.raises(ValueError):
        calculate_optimal_iterations(16, 0, strict=True)
    with pytest.raises(ValueError):
        calculate_optimal_iterations(16, 17)
    with pytest.raises(ValueError):
        calculate_optimal_iterations(0, 1)


def test_theoretical_probability_curve() -> None:
    curve = theoretical_probability_curve(16, 1, 5)
    assert len(curve) == 6
    assert math.isclose(float(curve[0]["theoretical_probability"]), 1 / 16, abs_tol=1e-12)
    assert curve[3]["theoretical_probability"] > curve[4]["theoretical_probability"]
    assert math.isclose(theoretical_success_probability(16, 1, 3), float(curve[3]["theoretical_probability"]))
