"""Optimal Grover iteration calculator and theoretical amplification formulas."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any


MARKED_COUNT_DEPENDENCE_NOTE = (
    "Optimal Grover iterations depend directly on the ratio M / N, where M is the number of "
    "marked solutions and N = 2^n is the total search-space size. Each Grover iteration rotates "
    "the statevector by 2*theta toward the solution subspace, where sin(theta) = sqrt(M / N). "
    "More marked states create a larger rotation angle theta, requiring fewer iterations to reach "
    "peak probability. Applying more than the optimal number of iterations rotates past pi/2, "
    "causing amplitude overshooting where target probability drops again."
)


@dataclass(frozen=True)
class OptimalIterationResult:
    """Theoretical Grover iteration recommendation and probability expectations."""

    search_space_size: int
    num_marked: int
    theta_radians: float
    exact_continuous_iterations: float
    asymptotic_estimate: float
    recommended_iterations: int
    expected_success_probability: float
    initial_probability: float
    edge_case: str
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        """Return a plain dictionary representation."""
        return asdict(self)


def theoretical_success_probability(N: int, M: int, iterations: int) -> float:
    """Compute exact theoretical probability of measuring a marked state after ``iterations``.

    Uses ``P(k) = sin^2((2k + 1) * theta)`` where ``sin(theta) = sqrt(M / N)``.
    """
    if N < 1:
        raise ValueError(f"Search space size N must be >= 1, got {N}.")
    if M < 0 or M > N:
        raise ValueError(f"Number of marked states M must satisfy 0 <= M <= N ({N}), got {M}.")
    if iterations < 0:
        raise ValueError(f"Iterations must be >= 0, got {iterations}.")
    if M == 0:
        return 0.0
    if M == N:
        return 1.0
    theta = math.asin(math.sqrt(M / N))
    return float(math.sin((2 * iterations + 1) * theta) ** 2)


def theoretical_probability_curve(
    N: int,
    M: int,
    max_iterations: int,
) -> list[dict[str, float | int]]:
    """Generate theoretical ``P(k)`` values for iterations ``0..max_iterations``."""
    if max_iterations < 0:
        raise ValueError(f"max_iterations must be >= 0, got {max_iterations}.")
    return [
        {
            "iterations": k,
            "oracle_queries": k,
            "theoretical_probability": theoretical_success_probability(N, M, k),
        }
        for k in range(max_iterations + 1)
    ]


def calculate_optimal_iterations(
    N: int,
    M: int = 1,
    *,
    strict: bool = False,
) -> OptimalIterationResult:
    """Calculate the theoretically optimal number of Grover iterations.

    Args:
        N: Total number of states in the search space (``N >= 1``).
        M: Number of marked solutions (``1 <= M <= N`` when ``strict=True``, or
            ``0 <= M <= N`` to handle edge cases gracefully).
        strict: If True, raise ``ValueError`` when ``M == 0``.
    """
    if isinstance(N, bool) or not isinstance(N, int) or N < 1:
        raise ValueError(f"Search space size N must be a positive integer, got {N!r}.")
    if isinstance(M, bool) or not isinstance(M, int):
        raise ValueError(f"Number of marked states M must be an integer, got {M!r}.")
    if M < 0 or M > N:
        raise ValueError(f"M must satisfy 0 <= M <= N ({N}), got {M}.")
    if strict and M < 1:
        raise ValueError(f"M must satisfy 1 <= M <= N ({N}) when strict=True, got {M}.")

    if M == 0:
        return OptimalIterationResult(
            search_space_size=N,
            num_marked=0,
            theta_radians=0.0,
            exact_continuous_iterations=0.0,
            asymptotic_estimate=0.0,
            recommended_iterations=0,
            expected_success_probability=0.0,
            initial_probability=0.0,
            edge_case="no_marked_states",
            explanation=(
                "No marked solutions exist (M = 0). Grover iterations cannot amplify an empty "
                "solution subspace, so 0 iterations are recommended (0% probability)."
            ),
        )

    if M == N:
        return OptimalIterationResult(
            search_space_size=N,
            num_marked=N,
            theta_radians=math.pi / 2.0,
            exact_continuous_iterations=0.0,
            asymptotic_estimate=0.0,
            recommended_iterations=0,
            expected_success_probability=1.0,
            initial_probability=1.0,
            edge_case="all_states_marked",
            explanation=(
                "Every state in the search space is marked (M = N). A uniform superposition "
                "already yields a valid state with 100% probability at 0 iterations."
            ),
        )

    theta = math.asin(math.sqrt(M / N))
    exact_k = (math.pi / (4.0 * theta)) - 0.5
    asymptotic_k = (math.pi / 4.0) * math.sqrt(N / M)

    # Evaluate nearby non-negative integer candidates to maximize sin^2((2k + 1) * theta).
    candidates = {
        0,
        max(0, math.floor(exact_k)),
        max(0, math.ceil(exact_k)),
        max(0, round(exact_k)),
    }
    best_k = max(sorted(candidates), key=lambda k: theoretical_success_probability(N, M, k))
    best_prob = theoretical_success_probability(N, M, best_k)

    edge_case = "majority_marked" if M > N / 2 else "normal"
    if edge_case == "majority_marked":
        note = (
            f"More than half the search space is marked (M={M} > N/2={N / 2:.1f}). "
            f"Initial probability is already {M / N:.2%}; peak occurs at {best_k} iteration(s) "
            f"({best_prob:.2%}). {MARKED_COUNT_DEPENDENCE_NOTE}"
        )
    else:
        note = (
            f"For N={N} states and M={M} marked solution(s), theta={theta:.4f} rad, "
            f"continuous optimum={exact_k:.3f}, and discrete optimal iterations={best_k} "
            f"(theoretical success probability {best_prob:.2%}). {MARKED_COUNT_DEPENDENCE_NOTE}"
        )

    return OptimalIterationResult(
        search_space_size=N,
        num_marked=M,
        theta_radians=float(theta),
        exact_continuous_iterations=float(exact_k),
        asymptotic_estimate=float(asymptotic_k),
        recommended_iterations=int(best_k),
        expected_success_probability=float(best_prob),
        initial_probability=float(M / N),
        edge_case=edge_case,
        explanation=note,
    )
