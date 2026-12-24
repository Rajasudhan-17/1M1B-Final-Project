"""Ideal quantum simulation wrappers using Qiskit 2.x Statevector and StatevectorSampler."""

from __future__ import annotations

from typing import Any

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

from config import DEFAULT_SEED, DEFAULT_SHOTS


def run_statevector_simulation(
    qc: QuantumCircuit,
    *,
    num_search_qubits: int | None = None,
) -> dict[str, Any]:
    """Compute exact statevector probabilities without shot noise.

    If ``num_search_qubits`` is smaller than ``qc.num_qubits`` (e.g. ancilla qubits
    are present), probabilities are marginalized over qubits ``0..num_search_qubits-1``.
    """
    clean_qc = qc.remove_final_measurements(inplace=False)
    sv = Statevector.from_instruction(clean_qc)

    n = num_search_qubits if num_search_qubits is not None else clean_qc.num_qubits
    if n < clean_qc.num_qubits:
        probs_raw = sv.probabilities_dict(qargs=list(range(n)))
    else:
        probs_raw = sv.probabilities_dict()

    full_probs = {
        format(idx, f"0{n}b"): float(probs_raw.get(format(idx, f"0{n}b"), 0.0))
        for idx in range(1 << n)
    }

    return {
        "num_search_qubits": n,
        "total_qubits": clean_qc.num_qubits,
        "probabilities": full_probs,
        "statevector": sv,
    }


def run_ideal_sampler(
    qc: QuantumCircuit,
    *,
    shots: int = DEFAULT_SHOTS,
    seed: int | None = DEFAULT_SEED,
    register_name: str = "meas",
) -> dict[str, int]:
    """Execute a measured circuit using Qiskit 2.x ``StatevectorSampler``."""
    if isinstance(shots, bool) or not isinstance(shots, int) or shots < 1:
        raise ValueError(f"shots must be a positive integer, got {shots!r}.")
    if qc.num_clbits == 0:
        raise ValueError("Circuit must include classical measurements for StatevectorSampler.")

    sampler = StatevectorSampler(seed=seed)
    job = sampler.run([qc], shots=shots)
    pub_result = job.result()[0]

    data_bin = pub_result.data
    if hasattr(data_bin, register_name):
        counts = getattr(data_bin, register_name).get_counts()
    else:
        counts = pub_result.join_data().get_counts()

    return {str(bitstring): int(count) for bitstring, count in counts.items()}
