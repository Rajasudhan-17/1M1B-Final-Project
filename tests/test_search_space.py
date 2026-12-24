"""Phase 1 tests: search-space generation, target validation, superposition, and classical baseline."""

from __future__ import annotations

import math
import pytest

from benchmarks.classical_search import classical_linear_search, classical_query_bounds
from quantum.search_space import (
    create_superposition_circuit,
    generate_bitstrings,
    generate_search_space,
    validate_qubit_count,
    validate_target_bitstring,
    verify_uniform_superposition,
)


@pytest.mark.parametrize("n,expected_n_states", [(2, 4), (3, 8), (4, 16)])
def test_search_space_generation_counts(n: int, expected_n_states: int) -> None:
    target = "0" * (n - 1) + "1"
    space = generate_search_space(n, target)

    assert space.num_qubits == n
    assert space.total_states == expected_n_states
    assert len(space.bitstrings) == expected_n_states
    assert len(set(space.bitstrings)) == expected_n_states
    assert space.bitstrings[0] == "0" * n
    assert space.bitstrings[-1] == "1" * n
    assert space.marked_states == (target,)
    assert space.num_marked == 1
    assert len(space.unmarked_states) == expected_n_states - 1
    assert target not in space.unmarked_states


def test_search_space_multiple_marked_solutions() -> None:
    space = generate_search_space(4, ["0110", "1001", "0110"])
    assert space.total_states == 16
    assert space.marked_states == ("0110", "1001")
    assert space.num_marked == 2
    assert len(space.unmarked_states) == 14
    assert math.isclose(space.target_info["initial_marked_probability"], 2 / 16)


def test_target_validation_rejects_invalid_inputs() -> None:
    assert validate_target_bitstring("1011", 4) == "1011"

    with pytest.raises(ValueError, match="length"):
        validate_target_bitstring("101", 4)

    with pytest.raises(ValueError, match="non-binary"):
        validate_target_bitstring("1021", 4)

    with pytest.raises(TypeError):
        validate_target_bitstring(1011, 4)  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="between"):
        validate_qubit_count(1)

    with pytest.raises(TypeError):
        validate_qubit_count(True)  # type: ignore[arg-type]


@pytest.mark.parametrize("n", [2, 3, 4])
def test_uniform_superposition_statevector(n: int) -> None:
    result = verify_uniform_superposition(n)
    expected_prob = 1.0 / (1 << n)

    assert result["is_uniform"] is True
    assert result["total_states"] == (1 << n)
    assert len(result["probabilities"]) == (1 << n)
    assert math.isclose(result["expected_probability"], expected_prob)
    assert result["max_probability_error"] < 1e-12

    qc = create_superposition_circuit(n)
    assert qc.num_qubits == n
    assert qc.count_ops().get("h") == n


def test_classical_search_baseline_and_bounds() -> None:
    bitstrings = generate_bitstrings(4)

    res = classical_linear_search(bitstrings, "1011")
    assert res.found is True
    assert res.found_state == "1011"
    assert res.queries_used == 12  # 1011 is index 11 -> 12th state checked
    assert res.search_space_size == 16
    assert math.isclose(res.average_theoretical_queries, 8.5)
    assert res.worst_case_queries == 16

    multi_bounds = classical_query_bounds(16, 2)
    assert math.isclose(float(multi_bounds["average_queries"]), 17 / 3)
    assert multi_bounds["worst_case_queries"] == 15

    miss = classical_linear_search(bitstrings, lambda s: False)
    assert miss.found is False
    assert miss.found_state is None
    assert miss.queries_used == 16
