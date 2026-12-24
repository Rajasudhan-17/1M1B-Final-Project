"""Grover diffusion operator (inversion about the mean) and verification."""

from __future__ import annotations

from typing import Any

import numpy as np
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit import Gate
from qiskit.quantum_info import Operator, Statevector

from config import MAX_QUBITS
from quantum.circuit_metrics import extract_circuit_metrics
from quantum.phase_oracle import apply_multi_controlled_z, create_target_oracle
from quantum.search_space import create_superposition_circuit, validate_qubit_count, validate_target_bitstring


INVERSION_ABOUT_MEAN_EXPLANATION = (
    "Grover's diffusion operator D = 2|s><s| - I reflects every state's amplitude across the "
    "average amplitude mu of the entire superposition: alpha_x -> 2*mu - alpha_x. "
    "After the phase oracle flips the target state's amplitude to negative, the average "
    "amplitude drops slightly below +1/sqrt(N). Reflecting across mu pushes all unmarked "
    "amplitudes slightly down while catapulting the negative target amplitude far upward "
    "into a large positive amplitude."
)


def create_diffuser(
    n: int,
    *,
    name: str | None = None,
    as_gate: bool = False,
) -> QuantumCircuit | Gate:
    """Create the n-qubit Grover diffusion operator ``D = 2|s><s| - I``.

    Circuit structure:
        1. Apply Hadamard gates ``H`` to all ``n`` search qubits.
        2. Apply ``X`` gates to all ``n`` search qubits.
        3. Apply multi-controlled ``Z`` across all ``n`` search qubits.
        4. Reverse the ``X`` gates.
        5. Apply Hadamard gates ``H`` again.

    Notes:
        Steps 1-5 implement ``H^{otimes n}(I - 2|0><0|)H^{otimes n} = -(2|s><s| - I)``.
        Setting ``global_phase = pi`` removes the overall ``-1`` factor so the unitary
        matrix matches ``2|s><s| - I`` directly with zero extra physical gates.
    """
    validate_qubit_count(n, min_qubits=2, max_qubits=MAX_QUBITS)
    qreg = QuantumRegister(n, "q")
    circuit_name = name or f"Diffuser({n})"
    qc = QuantumCircuit(qreg, name=circuit_name)

    qc.h(qreg)
    qc.x(qreg)
    apply_multi_controlled_z(qc, list(range(n)))
    qc.x(qreg)
    qc.h(qreg)
    qc.global_phase = np.pi

    return qc.to_gate(label=circuit_name) if as_gate else qc


def verify_diffuser(n: int, sample_target: str | None = None) -> dict[str, Any]:
    """Verify the diffuser mathematically against ``2|s><s| - I`` and via Statevector."""
    validate_qubit_count(n, min_qubits=2, max_qubits=MAX_QUBITS)
    target = validate_target_bitstring(
        sample_target if sample_target is not None else ("1011" if n == 4 else "0" * (n - 1) + "1"),
        n,
    )

    diffuser = create_diffuser(n)
    metrics = extract_circuit_metrics(diffuser, include_transpiled=True)

    # 1. Mathematical unitary matrix check: U == 2|s><s| - I
    unitary = Operator(diffuser).data
    dim = 1 << n
    s_vec = np.ones((dim, 1), dtype=complex) / np.sqrt(dim)
    expected_unitary = 2.0 * (s_vec @ s_vec.conj().T) - np.eye(dim, dtype=complex)
    unitary_matches = bool(np.allclose(unitary, expected_unitary, atol=1e-10))

    # 2. Statevector inversion-about-the-mean check after marking ``target``
    pre_diff = create_superposition_circuit(n)
    pre_diff.compose(create_target_oracle(target), qubits=range(n), inplace=True)
    sv_before = Statevector.from_instruction(pre_diff)

    post_diff = pre_diff.copy()
    post_diff.compose(diffuser, qubits=range(n), inplace=True)
    sv_after = Statevector.from_instruction(post_diff)

    amps_before = np.real(sv_before.data)
    amps_after = np.real(sv_after.data)
    mean_before = float(np.mean(amps_before))
    expected_after = 2.0 * mean_before - amps_before
    inversion_matches = bool(np.allclose(amps_after, expected_after, atol=1e-10))

    bitstrings = [format(idx, f"0{n}b") for idx in range(dim)]
    target_idx = int(target, 2)

    return {
        "num_qubits": n,
        "sample_target": target,
        "unitary_matches_exact": unitary_matches,
        "inversion_about_mean_matches": inversion_matches,
        "is_valid": bool(unitary_matches and inversion_matches),
        "mean_amplitude_before_diffusion": mean_before,
        "target_amplitude_before": float(amps_before[target_idx]),
        "target_amplitude_after": float(amps_after[target_idx]),
        "target_probability_after": float(amps_after[target_idx] ** 2),
        "amplitudes_before": dict(zip(bitstrings, [float(x) for x in amps_before])),
        "amplitudes_after": dict(zip(bitstrings, [float(x) for x in amps_after])),
        "metrics": metrics,
        "circuit": diffuser,
        "explanation": INVERSION_ABOUT_MEAN_EXPLANATION,
    }
