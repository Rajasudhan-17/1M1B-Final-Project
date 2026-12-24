"""Quantum Grover benchmark execution with wall-clock simulation timing."""

from __future__ import annotations

import time
from typing import Any, Sequence

from config import DEFAULT_SEED, DEFAULT_SHOTS
from quantum.diffuser import create_diffuser
from quantum.grover_engine import run_grover
from quantum.iteration_optimizer import calculate_optimal_iterations
from quantum.phase_oracle import create_multi_target_oracle
from quantum.search_space import validate_qubit_count, validate_targets


def benchmark_quantum_grover(
    n: int,
    targets: str | Sequence[str] | None = None,
    *,
    shots: int = DEFAULT_SHOTS,
    iterations: int | None = None,
    seed: int | None = DEFAULT_SEED,
) -> dict[str, Any]:
    """Run and time an actual Grover search circuit on Qiskit's StatevectorSampler.

    Explicitly separates ``grover_iterations`` (= ``oracle_queries`` per run) from
    ``measurement_shots`` (independent prepare-and-measure repetitions) and from
    ``quantum_simulation_time_ms`` (classical CPU time to simulate the circuit).
    """
    validate_qubit_count(n)
    validated_targets = validate_targets(targets, n)
    N = 1 << n
    M = len(validated_targets)
    opt = calculate_optimal_iterations(N, M)
    chosen_iterations = opt.recommended_iterations if iterations is None else iterations

    t0 = time.perf_counter()
    oracle = create_multi_target_oracle(validated_targets, n=n)
    diffuser = create_diffuser(n)
    res = run_grover(
        oracle,
        diffuser,
        n,
        iterations=chosen_iterations,
        shots=shots,
        target_states=validated_targets,
        seed=seed,
        include_statevector=True,
        include_transpiled_metrics=True,
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    return {
        "num_qubits": n,
        "search_space_size": N,
        "num_marked": M,
        "targets": validated_targets,
        "grover_iterations": chosen_iterations,
        "quantum_oracle_queries": chosen_iterations,
        "measurement_shots": shots,
        "target_probability": res.target_probability,
        "statevector_probability": res.statevector_target_probability,
        "circuit_depth": res.metrics["depth"],
        "gate_count": res.metrics["gate_count"],
        "transpiled_depth": res.metrics["transpiled_depth"],
        "transpiled_cx_count": res.metrics["transpiled_cx_count"],
        "quantum_simulation_time_ms": elapsed_ms,
        "execution_result": res,
    }
