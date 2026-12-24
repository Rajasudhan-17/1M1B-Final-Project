"""Phase 3 tests: modular Grover search engine and ideal StatevectorSampler execution."""

from __future__ import annotations

import math
import pytest

from quantum.diffuser import create_diffuser
from quantum.grover_engine import build_grover_circuit, run_grover
from quantum.iteration_optimizer import calculate_optimal_iterations, theoretical_success_probability
from quantum.phase_oracle import create_multi_target_oracle, create_target_oracle


def test_grover_4qubit_target_1011_optimal_amplification() -> None:
    n = 4
    target = "1011"
    oracle = create_target_oracle(target)
    diffuser = create_diffuser(n)
    opt = calculate_optimal_iterations(1 << n, 1)

    res = run_grover(
        oracle,
        diffuser,
        n,
        iterations=opt.recommended_iterations,
        shots=1024,
        target_states=target,
        seed=42,
    )

    assert res.num_qubits == 4
    assert res.iterations == 3
    assert sum(res.counts.values()) == 1024
    assert res.most_frequent_state == target
    assert res.target_probability > 0.90
    assert res.statevector_target_probability is not None
    assert math.isclose(
        res.statevector_target_probability,
        theoretical_success_probability(16, 1, 3),
        abs_tol=1e-9,
    )
    assert res.metrics["depth"] > 0
    assert res.metrics["transpiled_cx_count"] > 0
    assert res.metadata["oracle_queries"] == 3
    assert res.metadata["measurement_shots"] == 1024


def test_grover_2qubit_exact_single_iteration() -> None:
    oracle = create_target_oracle("10")
    diffuser = create_diffuser(2)
    res = run_grover(oracle, diffuser, 2, iterations=1, shots=512, target_states="10", seed=7)

    # For N=4, M=1, r=1 gives 100% theoretical probability
    assert res.counts["10"] == 512
    assert math.isclose(res.target_probability, 1.0, abs_tol=1e-12)
    assert res.statevector_target_probability is not None
    assert math.isclose(res.statevector_target_probability, 1.0, abs_tol=1e-10)


def test_grover_multi_target_oracle() -> None:
    targets = ["0110", "1001"]
    oracle = create_multi_target_oracle(targets)
    diffuser = create_diffuser(4)
    res = run_grover(oracle, diffuser, 4, iterations=2, shots=1024, target_states=targets, seed=42)

    assert res.target_probability > 0.88
    assert res.statevector_target_probability is not None
    assert math.isclose(
        res.statevector_target_probability,
        theoretical_success_probability(16, 2, 2),
        abs_tol=1e-9,
    )


def test_grover_circuit_validation() -> None:
    oracle = create_target_oracle("1011")
    diffuser = create_diffuser(4)
    qc0 = build_grover_circuit(oracle, diffuser, 4, iterations=0)
    assert qc0.num_qubits == 4
    assert qc0.num_clbits == 4

    with pytest.raises(ValueError):
        build_grover_circuit(oracle, diffuser, 4, iterations=-1)
    with pytest.raises(ValueError):
        build_grover_circuit(oracle, create_diffuser(3), 4, iterations=1)
