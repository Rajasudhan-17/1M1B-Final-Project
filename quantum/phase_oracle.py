"""Reusable quantum phase oracle builders and statevector verification."""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit import Gate
from qiskit.quantum_info import Statevector

from quantum.search_space import (
    create_superposition_circuit,
    validate_target_bitstring,
    validate_targets,
)


PHASE_KICKBACK_EXPLANATION = (
    "Phase oracles encode the solution in the quantum phase (sign) rather than in bit values: "
    "O|x> = (-1)^{f(x)}|x>. Because measurement probabilities depend on |amplitude|^2, flipping "
    "the sign of |target> from +1/sqrt(N) to -1/sqrt(N) leaves its measurement probability "
    "unchanged at 1/N. Measuring immediately after the oracle therefore yields a uniform "
    "distribution—interference from the Grover diffuser is required to convert phase differences "
    "into measurable probability differences."
)


def apply_multi_controlled_z(qc: QuantumCircuit, qubits: Sequence[int]) -> None:
    """Apply a multi-controlled Z gate across ``qubits`` (marks ``|11...1>`` with ``-1``).

    For 1 qubit this applies ``Z``; for 2 qubits it applies ``CZ``; for ``n >= 3``
    qubits it uses the exact identity ``Z = H X H`` on the final qubit to realize
    ``C^{n-1}Z`` via ``H - MCX - H``.
    """
    qubit_indices = list(qubits)
    num_qubits = len(qubit_indices)
    if num_qubits == 0:
        raise ValueError("At least one qubit is required for controlled-Z.")
    if num_qubits == 1:
        qc.z(qubit_indices[0])
    elif num_qubits == 2:
        qc.cz(qubit_indices[0], qubit_indices[1])
    else:
        controls = qubit_indices[:-1]
        target = qubit_indices[-1]
        qc.h(target)
        qc.mcx(controls, target)
        qc.h(target)


def create_target_oracle(
    target_string: str,
    *,
    name: str | None = None,
    as_gate: bool = False,
) -> QuantumCircuit | Gate:
    """Create a phase oracle circuit (or Gate) that flips the phase of ``|target_string>``.

    Follows Qiskit little-endian ordering where ``target_string[-1]`` corresponds
    to ``qubit[0]`` and ``target_string[0]`` corresponds to ``qubit[n - 1]``.

    Circuit steps:
        1. Apply ``X`` gates to qubits whose target bit is ``'0'``.
        2. Apply multi-controlled ``Z`` across all qubits (flips ``|11...1>``).
        3. Undo the ``X`` gates applied in step 1.
    """
    if not isinstance(target_string, str):
        raise TypeError(f"target_string must be a str, got {type(target_string).__name__}.")
    n = len(target_string.strip())
    validated = validate_target_bitstring(target_string, n)

    qreg = QuantumRegister(n, "q")
    circuit_name = name or f"Oracle({validated})"
    qc = QuantumCircuit(qreg, name=circuit_name)

    # Reverse string so index i aligns with qubit[i] in Qiskit little-endian order.
    zero_qubits = [idx for idx, bit in enumerate(reversed(validated)) if bit == "0"]
    for idx in zero_qubits:
        qc.x(qreg[idx])

    apply_multi_controlled_z(qc, list(range(n)))

    for idx in zero_qubits:
        qc.x(qreg[idx])

    return qc.to_gate(label=circuit_name) if as_gate else qc


def create_multi_target_oracle(
    targets: str | Sequence[str],
    n: int | None = None,
    *,
    name: str | None = None,
    as_gate: bool = False,
) -> QuantumCircuit | Gate:
    """Create a phase oracle marking one or more target bitstrings with phase ``-1``."""
    target_list = [targets] if isinstance(targets, str) else list(targets)
    if not target_list:
        raise ValueError("At least one target bitstring is required.")
    inferred_n = n if n is not None else len(target_list[0].strip())
    validated_targets = validate_targets(target_list, inferred_n)

    qreg = QuantumRegister(inferred_n, "q")
    label = name or f"Oracle({','.join(validated_targets)})"
    qc = QuantumCircuit(qreg, name=label)

    for target in validated_targets:
        sub_oracle = create_target_oracle(target)
        qc.compose(sub_oracle, qubits=qreg, inplace=True)

    return qc.to_gate(label=label) if as_gate else qc


def verify_phase_oracle(
    oracle: QuantumCircuit,
    expected_targets: str | Sequence[str],
    *,
    num_search_qubits: int | None = None,
) -> dict[str, Any]:
    """Verify via exact Statevector that ``oracle`` flips only ``expected_targets``.

    Prepares a uniform superposition on the search register, applies ``oracle``,
    and checks amplitudes and phases across all ``2^n`` computational basis states.
    """
    n = num_search_qubits or oracle.num_qubits
    targets = set(validate_targets(expected_targets, n))

    test_qc = create_superposition_circuit(n)
    if oracle.num_qubits != n:
        raise ValueError(
            f"Oracle qubit count ({oracle.num_qubits}) does not match search qubits ({n}); "
            "use the Sudoku oracle verifier when ancillas are present."
        )
    test_qc.compose(oracle, qubits=range(n), inplace=True)

    sv = Statevector.from_instruction(test_qc)
    expected_amp = 1.0 / np.sqrt(1 << n)
    amplitudes = {
        format(idx, f"0{n}b"): complex(sv.data[idx]) for idx in range(1 << n)
    }
    probabilities = {state: float(abs(amp) ** 2) for state, amp in amplitudes.items()}

    marked_phases_correct = all(
        np.isclose(amplitudes[state].real, -expected_amp, atol=1e-10)
        and np.isclose(amplitudes[state].imag, 0.0, atol=1e-10)
        for state in targets
    )
    unmarked_phases_correct = all(
        np.isclose(amplitudes[state].real, expected_amp, atol=1e-10)
        and np.isclose(amplitudes[state].imag, 0.0, atol=1e-10)
        for state in amplitudes
        if state not in targets
    )
    probs_remain_uniform = all(
        np.isclose(prob, 1.0 / (1 << n), atol=1e-10) for prob in probabilities.values()
    )

    return {
        "num_qubits": n,
        "expected_targets": sorted(targets),
        "amplitudes": {k: float(v.real) for k, v in amplitudes.items()},
        "probabilities": probabilities,
        "marked_phases_inverted": bool(marked_phases_correct),
        "unmarked_phases_unchanged": bool(unmarked_phases_correct),
        "probabilities_remain_uniform": bool(probs_remain_uniform),
        "is_valid": bool(marked_phases_correct and unmarked_phases_correct),
        "explanation": PHASE_KICKBACK_EXPLANATION,
    }
