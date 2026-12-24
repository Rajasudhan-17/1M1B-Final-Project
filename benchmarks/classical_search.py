"""Classical unstructured search baseline and query complexity helpers."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable, Sequence


@dataclass(frozen=True)
class ClassicalSearchResult:
    """Outcome of a classical sequential unstructured search."""

    search_space_size: int
    num_marked: int
    queries_used: int
    found: bool
    found_state: str | None
    checked_states: tuple[str, ...]
    average_theoretical_queries: float
    worst_case_queries: int


def classical_query_bounds(search_space_size: int, num_marked: int = 1) -> dict[str, float | int]:
    """Compute exact classical query bounds for unstructured search.

    For ``N`` items containing ``M`` valid solutions (with ``1 <= M <= N``):
    - Best case: ``1`` query.
    - Expected (average) queries in a uniform random order without replacement:
      ``(N + 1) / (M + 1)``.
    - Worst case to guarantee finding a solution: ``N - M + 1`` queries.
    """
    if search_space_size < 1:
        raise ValueError(f"Search space size N must be >= 1, got {search_space_size}.")
    if num_marked < 0 or num_marked > search_space_size:
        raise ValueError(
            f"num_marked must satisfy 0 <= M <= N ({search_space_size}), got {num_marked}."
        )
    if num_marked == 0:
        return {
            "search_space_size": search_space_size,
            "num_marked": 0,
            "best_case_queries": search_space_size,
            "average_queries": float(search_space_size),
            "worst_case_queries": search_space_size,
        }
    return {
        "search_space_size": search_space_size,
        "num_marked": num_marked,
        "best_case_queries": 1,
        "average_queries": (search_space_size + 1) / (num_marked + 1),
        "worst_case_queries": search_space_size - num_marked + 1,
    }


def classical_linear_search(
    bitstrings: Sequence[str],
    target_or_predicate: str | Sequence[str] | set[str] | Callable[[str], bool],
    *,
    shuffle: bool = False,
    seed: int | None = None,
) -> ClassicalSearchResult:
    """Run an actual classical query-by-query search across ``bitstrings``.

    Args:
        bitstrings: Candidate states representing the search space.
        target_or_predicate: Either a target bitstring, collection of marked bitstrings,
            or a boolean predicate ``f(state) -> bool`` returning True on valid states.
        shuffle: If True, inspect states in a randomized order (simulating unknown target position).
        seed: Optional RNG seed used when ``shuffle=True``.
    """
    candidates = list(bitstrings)
    if not candidates:
        raise ValueError("bitstrings must not be empty.")

    if callable(target_or_predicate):
        predicate = target_or_predicate
    elif isinstance(target_or_predicate, str):
        predicate = lambda s: s == target_or_predicate  # noqa: E731
    else:
        marked_set = set(target_or_predicate)
        predicate = lambda s: s in marked_set  # noqa: E731

    num_marked = sum(1 for state in candidates if predicate(state))
    bounds = classical_query_bounds(len(candidates), num_marked)

    order = list(candidates)
    if shuffle:
        rng = random.Random(seed)
        rng.shuffle(order)

    checked: list[str] = []
    for queries, candidate in enumerate(order, start=1):
        checked.append(candidate)
        if predicate(candidate):
            return ClassicalSearchResult(
                search_space_size=len(candidates),
                num_marked=num_marked,
                queries_used=queries,
                found=True,
                found_state=candidate,
                checked_states=tuple(checked),
                average_theoretical_queries=float(bounds["average_queries"]),
                worst_case_queries=int(bounds["worst_case_queries"]),
            )

    return ClassicalSearchResult(
        search_space_size=len(candidates),
        num_marked=num_marked,
        queries_used=len(order),
        found=False,
        found_state=None,
        checked_states=tuple(checked),
        average_theoretical_queries=float(bounds["average_queries"]),
        worst_case_queries=int(bounds["worst_case_queries"]),
    )
