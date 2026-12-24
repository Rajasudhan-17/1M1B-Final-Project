"""Modular Grover search engine supporting arbitrary phase oracles and diffusers."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Sequence

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

from config import DEFAULT_SEED, DEFAULT_SHOTS, MAX_QUBITS
from quantum.circuit_metrics import extract_circuit_metrics
from quantum.search_space import validate_qubit_count, validate_targets
from simulators.ideal_simulator import run_ideal_sampler, run_statevector_simulation


@dataclass
class GroverExecutionResult:
    """Complete output of a Grover quantum search execution."""

    num_qubits: int
    total_qubits: int
    iterations: int
    shots: int
    targets: tuple[str, ...]
    counts: dict[str, int]
    probabilities: dict[str, float]
    target_probability: float
    individual_target_probabilities: dict[str, float]
    most_frequent_state: str
    most_frequent_probability: float
    statevector_probabilities: dict[str, float] | None
    statevector_target_probability: float | None
    circuit: QuantumCircuit
    metrics: dict[str, Any]
    metadata: dict[str, Any]

    def to_summary_dict(self) -> dict[str, Any]:
        """Return serializable summary metrics (excluding the QuantumCircuit object)."""
        data = asdict(self)
        data.pop("circuit", None)
        return data


def build_grover_circuit(
    oracle: QuantumCircuit,
    diffuser: QuantumCircuit,
    n: int,
    iterations: int,
    *,
    measure: bool = True,
    add_barriers: bool = True,
    ancilla_init: QuantumCircuit | None = None,
) -> QuantumCircuit:
    """Assemble a complete Grover search circuit from modular oracle and diffuser blocks.

    Args:
        oracle: Phase oracle circuit acting on ``n`` search qubits (plus optional ancillas).
        diffuser: ``n``-qubit diffusion operator circuit.
        n: Number of search qubits.
        iterations: Number of oracle-diffuser iterations to apply (``>= 0``).
        measure: Whether to measure the ``n`` search qubits at the end.
        add_barriers: Whether to separate initialization and Grover steps with barriers.
        ancilla_init: Optional initialization circuit applied once to ancilla qubits.
    """
    validate_qubit_count(n, min_qubits=2, max_qubits=MAX_QUBITS)
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 0:
        raise ValueError(f"iterations must be an integer >= 0, got {iterations!r}.")
    if oracle.num_qubits < n:
        raise ValueError(
            f"Oracle has {oracle.num_qubits} qubits, which is fewer than search qubits n={n}."
        )
    if diffuser.num_qubits != n:
        raise ValueError(
            f"Diffuser must act on exactly n={n} qubits, got {diffuser.num_qubits}."
        )

    num_ancillas = oracle.num_qubits - n
    search_reg = QuantumRegister(n, "q")
    registers: list[QuantumRegister | ClassicalRegister] = [search_reg]

    anc_reg: QuantumRegister | None = None
    if num_ancillas > 0:
        anc_reg = QuantumRegister(num_ancillas, "anc")
        registers.append(anc_reg)

    meas_reg: ClassicalRegister | None = None
    if measure:
        meas_reg = ClassicalRegister(n, "meas")
        registers.append(meas_reg)

    qc = QuantumCircuit(*registers, name=f"Grover(n={n}, r={iterations})")

    # Step 1 & 2: Initialize uniform superposition across search qubits
    qc.h(search_reg)
    if anc_reg is not None and ancilla_init is not None:
        if ancilla_init.num_qubits != num_ancillas:
            raise ValueError(
                f"ancilla_init expects {num_ancillas} qubits, got {ancilla_init.num_qubits}."
            )
        qc.compose(ancilla_init, qubits=anc_reg, inplace=True)

    oracle_qubits = list(search_reg) + (list(anc_reg) if anc_reg is not None else [])

    # Steps 3-5: Repeat oracle + diffuser exactly `iterations` times
    for _ in range(iterations):
        if add_barriers:
            qc.barrier()
        qc.compose(oracle, qubits=oracle_qubits, inplace=True)
        if add_barriers:
            qc.barrier()
        qc.compose(diffuser, qubits=list(search_reg), inplace=True)

    # Step 6: Measure only the search register
    if measure and meas_reg is not None:
        if add_barriers:
            qc.barrier()
        qc.measure(search_reg, meas_reg)

    return qc


def run_grover(
    oracle: QuantumCircuit,
    diffuser: QuantumCircuit,
    n: int,
    iterations: int,
    shots: int = DEFAULT_SHOTS,
    *,
    target_states: str | Sequence[str] | None = None,
    seed: int | None = DEFAULT_SEED,
    include_statevector: bool = True,
    include_transpiled_metrics: bool = True,
    ancilla_init: QuantumCircuit | None = None,
) -> GroverExecutionResult:
    """Execute Grover's search algorithm using Qiskit ``StatevectorSampler``.

    Args:
        oracle: Quantum phase oracle circuit.
        diffuser: Grover diffusion operator circuit.
        n: Number of search qubits.
        iterations: Number of Grover iterations to run.
        shots: Number of measurement shots.
        target_states: Target bitstring(s) used to compute ``target_probability``.
        seed: Optional random seed for reproducible sampling.
        include_statevector: Whether to also compute exact Statevector probabilities.
        include_transpiled_metrics: Whether to extract transpiled CX/depth metrics.
        ancilla_init: Optional ancilla preparation circuit.
    """
    validated_targets = validate_targets(target_states, n, allow_empty=True)
    qc = build_grover_circuit(
        oracle,
        diffuser,
        n,
        iterations,
        measure=True,
        add_barriers=True,
        ancilla_init=ancilla_init,
    )

    raw_counts = run_ideal_sampler(qc, shots=shots, seed=seed, register_name="meas")
    all_states = [format(idx, f"0{n}b") for idx in range(1 << n)]
    full_counts = {state: int(raw_counts.get(state, 0)) for state in all_states}
    probabilities = {state: count / shots for state, count in full_counts.items()}

    individual_target_probs = {
        state: float(probabilities.get(state, 0.0)) for state in validated_targets
    }
    target_prob = float(sum(individual_target_probs.values()))

    most_frequent_state = max(full_counts, key=lambda s: full_counts[s])
    most_frequent_prob = float(probabilities[most_frequent_state])

    sv_probs: dict[str, float] | None = None
    sv_target_prob: float | None = None
    if include_statevector:
        sv_result = run_statevector_simulation(qc, num_search_qubits=n)
        sv_probs = sv_result["probabilities"]
        if validated_targets:
            sv_target_prob = float(sum(sv_probs.get(state, 0.0) for state in validated_targets))

    metrics = extract_circuit_metrics(qc, include_transpiled=include_transpiled_metrics)
    metadata = {
        "backend": "qiskit.primitives.StatevectorSampler",
        "seed": seed,
        "oracle_name": oracle.name,
        "diffuser_name": diffuser.name,
        "oracle_queries": iterations,
        "measurement_shots": shots,
        "search_space_size": 1 << n,
    }

    return GroverExecutionResult(
        num_qubits=n,
        total_qubits=qc.num_qubits,
        iterations=iterations,
        shots=shots,
        targets=validated_targets,
        counts=full_counts,
        probabilities=probabilities,
        target_probability=target_prob,
        individual_target_probabilities=individual_target_probs,
        most_frequent_state=most_frequent_state,
        most_frequent_probability=most_frequent_prob,
        statevector_probabilities=sv_probs,
        statevector_target_probability=sv_target_prob,
        circuit=qc,
        metrics=metrics,
        metadata=metadata,
    )
