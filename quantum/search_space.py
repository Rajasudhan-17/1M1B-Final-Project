"""Search space generation, bitstring validation, and uniform superposition setup.

Qiskit Bit-Ordering Convention
------------------------------
Throughout this project, a binary state string ``"b_{n-1}...b_1 b_0"`` follows
Qiskit's little-endian qubit ordering:
- ``b_0`` (the rightmost character, ``target[-1]``) corresponds to ``qubit[0]``.
- ``b_{n-1}`` (the leftmost character, ``target[0]``) corresponds to ``qubit[n - 1]``.

When measuring ``qubit[i]`` into classical bit ``c[i]``, Qiskit's measurement
counts and ``Statevector.probabilities_dict()`` return keys formatted identically
as ``"b_{n-1}...b_1 b_0"``.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Sequence

import numpy as np
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.quantum_info import Statevector

from config import DEFAULT_QUBITS, MAX_QUBITS, MIN_QUBITS


KNOWN_VS_UNKNOWN_TARGET_NOTE = (
    "Known Target (Testing Mode) vs. Constraint Oracle (Problem-Solving Mode): "
    "When testing Grover's algorithm with a known bitstring (e.g. '1011'), we already "
    "know the answer and construct a phase oracle specifically tuned to flip that state's "
    "phase—useful for benchmarking amplification and verifying circuit behavior. "
    "In real problem-solving (such as the 2x2 Mini-Sudoku solver), the solution is unknown "
    "beforehand; instead, the oracle encodes logical constraints (rules) in quantum gates "
    "so that any state satisfying all constraints automatically receives a phase flip."
)


@dataclass(frozen=True)
class SearchSpace:
    """Structured representation of an unstructured n-qubit search space."""

    num_qubits: int
    total_states: int
    bitstrings: tuple[str, ...]
    marked_states: tuple[str, ...]
    unmarked_states: tuple[str, ...]
    num_marked: int
    target_info: dict[str, Any]
    oracle_mode_explanation: str = KNOWN_VS_UNKNOWN_TARGET_NOTE

    def to_dict(self) -> dict[str, Any]:
        """Return a plain dictionary representation of the search space."""
        return asdict(self)


def validate_qubit_count(
    n: int,
    min_qubits: int = MIN_QUBITS,
    max_qubits: int = MAX_QUBITS,
) -> int:
    """Validate that ``n`` is an integer within interactive simulation limits."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"Number of qubits must be an integer, got {type(n).__name__}.")
    if n < min_qubits or n > max_qubits:
        raise ValueError(
            f"Number of qubits must be between {min_qubits} and {max_qubits} "
            f"for interactive execution (got {n})."
        )
    return n


def validate_target_bitstring(target: str, n: int) -> str:
    """Validate that ``target`` is a binary string of exact length ``n``."""
    validate_qubit_count(n, min_qubits=1, max_qubits=MAX_QUBITS)
    if not isinstance(target, str):
        raise TypeError(f"Target bitstring must be a string, got {type(target).__name__}.")
    cleaned = target.strip()
    if len(cleaned) != n:
        raise ValueError(
            f"Target bitstring '{cleaned}' has length {len(cleaned)}, expected {n}."
        )
    invalid_chars = sorted({ch for ch in cleaned if ch not in ("0", "1")})
    if invalid_chars:
        raise ValueError(
            f"Target bitstring '{cleaned}' contains non-binary characters: {invalid_chars}."
        )
    return cleaned


def validate_targets(
    targets: str | Sequence[str] | None,
    n: int,
    *,
    allow_empty: bool = False,
) -> tuple[str, ...]:
    """Validate one or more target bitstrings, deduplicating while preserving order."""
    if targets is None:
        if allow_empty:
            return ()
        default = "0" * (n - 1) + "1" if n != 4 else "1011"
        return (default,)

    raw_list = [targets] if isinstance(targets, str) else list(targets)
    if not raw_list:
        if allow_empty:
            return ()
        raise ValueError("At least one target bitstring must be specified.")

    seen: set[str] = set()
    validated: list[str] = []
    for item in raw_list:
        bitstring = validate_target_bitstring(item, n)
        if bitstring not in seen:
            seen.add(bitstring)
            validated.append(bitstring)
    return tuple(validated)


def generate_bitstrings(n: int) -> list[str]:
    """Generate all ``2**n`` binary basis states in lexicographical order."""
    validate_qubit_count(n, min_qubits=1, max_qubits=MAX_QUBITS)
    return [format(idx, f"0{n}b") for idx in range(1 << n)]


def generate_search_space(
    n: int = DEFAULT_QUBITS,
    targets: str | Sequence[str] | None = None,
    *,
    allow_empty_targets: bool = False,
) -> SearchSpace:
    """Create a dynamic unstructured search space of ``N = 2**n`` binary states.

    Args:
        n: Number of search qubits (between ``MIN_QUBITS`` and ``MAX_QUBITS``).
        targets: Single target bitstring or sequence of marked solution bitstrings.
            If ``None`` and ``allow_empty_targets`` is False, defaults to ``"1011"``
            for 4 qubits or ``"0...01"`` otherwise.
        allow_empty_targets: Whether an empty target set is permitted.

    Returns:
        A ``SearchSpace`` instance containing state counts, marked/unmarked lists,
        and target metadata.
    """
    validate_qubit_count(n)
    bitstrings = tuple(generate_bitstrings(n))
    marked = validate_targets(targets, n, allow_empty=allow_empty_targets)
    marked_set = set(marked)
    unmarked = tuple(state for state in bitstrings if state not in marked_set)

    total_states = 1 << n
    num_marked = len(marked)
    initial_success_prob = num_marked / total_states if total_states else 0.0

    target_info = {
        "targets": list(marked),
        "num_marked": num_marked,
        "num_unmarked": len(unmarked),
        "marked_indices": [int(state, 2) for state in marked],
        "initial_marked_probability": initial_success_prob,
        "uniform_state_probability": 1.0 / total_states,
        "target_mode": "known_test_target" if num_marked == 1 else "multi_solution_set",
    }

    return SearchSpace(
        num_qubits=n,
        total_states=total_states,
        bitstrings=bitstrings,
        marked_states=marked,
        unmarked_states=unmarked,
        num_marked=num_marked,
        target_info=target_info,
    )


def create_superposition_circuit(
    n: int,
    register_name: str = "q",
) -> QuantumCircuit:
    r"""Build an n-qubit circuit preparing a uniform superposition via Hadamard gates.

    Applies ``H`` to every qubit in ``|0>^{\otimes n}``, producing:
        ``|s> = (1 / sqrt(2^n)) * sum_{x=0}^{2^n - 1} |x>``
    """
    validate_qubit_count(n, min_qubits=1, max_qubits=MAX_QUBITS)
    qreg = QuantumRegister(n, register_name)
    qc = QuantumCircuit(qreg, name=f"UniformSuperposition({n})")
    qc.h(qreg)
    return qc


def verify_uniform_superposition(n: int) -> dict[str, Any]:
    """Simulate the uniform superposition circuit and verify equal state probabilities."""
    qc = create_superposition_circuit(n)
    sv = Statevector.from_instruction(qc)
    probs = {str(k): float(v) for k, v in sv.probabilities_dict().items()}
    expected = 1.0 / (1 << n)
    max_error = max(abs(p - expected) for p in probs.values())
    amplitudes = np.real_if_close(sv.data)
    return {
        "num_qubits": n,
        "total_states": 1 << n,
        "expected_probability": expected,
        "probabilities": probs,
        "max_probability_error": float(max_error),
        "is_uniform": bool(np.isclose(max_error, 0.0, atol=1e-12) and len(probs) == (1 << n)),
        "expected_amplitude": float(1.0 / np.sqrt(1 << n)),
        "amplitudes": amplitudes,
        "circuit": qc,
    }
