"""Theoretical query complexity analysis for classical vs. Grover search."""

from __future__ import annotations

import math
from typing import Sequence

import pandas as pd

from benchmarks.classical_search import classical_query_bounds
from quantum.iteration_optimizer import calculate_optimal_iterations


COMPLEXITY_EXPLANATION = (
    "Query Complexity vs. Wall-Clock Runtime: "
    "In an unstructured search space of size N = 2^n with M marked items, classical search "
    "requires O(N) oracle queries (average (N+1)/(M+1), worst-case N-M+1). Grover's algorithm "
    "achieves a provable quadratic query reduction to O(sqrt(N/M)) oracle calls—one oracle "
    "query per Grover iteration. Note two crucial distinctions: (1) measurement shots repeat "
    "the experiment to estimate probabilities and do NOT count as extra queries within a single "
    "Grover run; (2) simulating a quantum computer on a classical CPU tracks 2^n amplitudes, so "
    "simulator wall-clock time is not faster than classical search—the advantage is in quantum "
    "query complexity on quantum hardware."
)


def analyze_scaling(
    qubit_range: Sequence[int] = (2, 3, 4, 5, 6),
    num_marked: int = 1,
) -> pd.DataFrame:
    """Compute theoretical classical vs. Grover query scaling across qubit counts."""
    rows: list[dict[str, float | int]] = []
    for n in qubit_range:
        N = 1 << n
        if num_marked > N:
            raise ValueError(f"num_marked={num_marked} exceeds search space N={N} for n={n}.")
        c_bounds = classical_query_bounds(N, num_marked)
        q_opt = calculate_optimal_iterations(N, num_marked)
        q_queries = q_opt.recommended_iterations
        speedup_avg = (
            float(c_bounds["average_queries"]) / q_queries if q_queries > 0 else 1.0
        )
        speedup_worst = (
            float(c_bounds["worst_case_queries"]) / q_queries if q_queries > 0 else 1.0
        )
        rows.append(
            {
                "num_qubits": n,
                "search_space_size": N,
                "num_marked": num_marked,
                "classical_avg_queries": float(c_bounds["average_queries"]),
                "classical_worst_queries": int(c_bounds["worst_case_queries"]),
                "quantum_oracle_queries": q_queries,
                "sqrt_N_over_M": math.sqrt(N / num_marked),
                "theoretical_quantum_probability": q_opt.expected_success_probability,
                "query_speedup_vs_avg": speedup_avg,
                "query_speedup_vs_worst": speedup_worst,
            }
        )
    return pd.DataFrame(rows)
