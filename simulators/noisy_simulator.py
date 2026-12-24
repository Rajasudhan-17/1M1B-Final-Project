"""Qiskit Aer noisy quantum simulation with configurable depolarizing and readout noise."""

from __future__ import annotations

from typing import Any

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

from config import DEFAULT_SEED, DEFAULT_SHOTS, DEFAULT_TWO_QUBIT_DEPOLARIZING_ERROR


def _validate_prob(val: float, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise TypeError(f"{name} must be a number, got {type(val).__name__}.")
    fval = float(val)
    if fval < 0.0 or fval > 1.0:
        raise ValueError(f"{name} must be between 0.0 and 1.0, got {fval}.")
    return fval


def build_depolarizing_noise_model(
    two_qubit_error: float = DEFAULT_TWO_QUBIT_DEPOLARIZING_ERROR,
    single_qubit_error: float = 0.0,
    readout_error: float = 0.0,
) -> NoiseModel:
    """Create a Qiskit Aer ``NoiseModel`` for transpiled ``u`` and ``cx`` circuits."""
    p2 = _validate_prob(two_qubit_error, "two_qubit_error")
    p1 = _validate_prob(single_qubit_error, "single_qubit_error")
    pr = _validate_prob(readout_error, "readout_error")

    noise_model = NoiseModel()
    if p2 > 0.0:
        noise_model.add_all_qubit_quantum_error(depolarizing_error(p2, 2), ["cx"])
    if p1 > 0.0:
        noise_model.add_all_qubit_quantum_error(
            depolarizing_error(p1, 1), ["u", "u3", "x", "sx", "rz", "id"]
        )
    if pr > 0.0:
        ro = ReadoutError([[1.0 - pr, pr], [pr, 1.0 - pr]])
        noise_model.add_all_qubit_readout_error(ro)

    return noise_model


def run_noisy_aer_simulation(
    qc: QuantumCircuit,
    *,
    num_search_qubits: int | None = None,
    two_qubit_error: float = DEFAULT_TWO_QUBIT_DEPOLARIZING_ERROR,
    single_qubit_error: float = 0.0,
    readout_error: float = 0.0,
    shots: int = DEFAULT_SHOTS,
    seed: int | None = DEFAULT_SEED,
) -> dict[str, Any]:
    """Transpile ``qc`` into ``['u', 'cx']`` and run on ``AerSimulator`` with noise."""
    if qc.num_clbits == 0:
        raise ValueError("Circuit must include measurements for AerSimulator execution.")
    if isinstance(shots, bool) or not isinstance(shots, int) or shots < 1:
        raise ValueError(f"shots must be a positive integer, got {shots!r}.")

    noise_model = build_depolarizing_noise_model(
        two_qubit_error=two_qubit_error,
        single_qubit_error=single_qubit_error,
        readout_error=readout_error,
    )
    simulator = AerSimulator(noise_model=noise_model, seed_simulator=seed)

    # Always decompose multi-controlled gates into ['u', 'cx'] so 2-qubit errors attach cleanly.
    transpiled = transpile(qc, basis_gates=["u", "cx"], optimization_level=1)
    t_ops = {str(k): int(v) for k, v in transpiled.count_ops().items()}

    raw_counts = simulator.run(transpiled, shots=shots).result().get_counts()
    n = num_search_qubits if num_search_qubits is not None else qc.num_clbits
    all_states = [format(idx, f"0{n}b") for idx in range(1 << n)]
    full_counts = {state: int(raw_counts.get(state, 0)) for state in all_states}
    probabilities = {state: count / shots for state, count in full_counts.items()}

    noisy_instructions = list(noise_model.noise_instructions)
    noise_applied = any(t_ops.get(instr, 0) > 0 for instr in noisy_instructions)

    return {
        "backend": "qiskit_aer.AerSimulator",
        "two_qubit_error": float(two_qubit_error),
        "single_qubit_error": float(single_qubit_error),
        "readout_error": float(readout_error),
        "shots": shots,
        "counts": full_counts,
        "probabilities": probabilities,
        "transpiled_depth": int(transpiled.depth()),
        "transpiled_gate_count": int(sum(v for k, v in t_ops.items() if k != "barrier")),
        "transpiled_cx_count": int(t_ops.get("cx", 0)),
        "transpiled_operation_counts": t_ops,
        "noisy_instructions": noisy_instructions,
        "noise_applied_to_circuit": bool(noise_applied),
        "transpiled_circuit": transpiled,
    }
