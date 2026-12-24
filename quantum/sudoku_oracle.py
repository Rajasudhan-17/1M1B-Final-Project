"""2x2 binary Mini-Sudoku classical constraint checker and quantum phase oracle."""

from __future__ import annotations

from typing import Any

import numpy as np
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit import Gate
from qiskit.quantum_info import Statevector

from quantum.search_space import generate_bitstrings, validate_target_bitstring


# Each tuple represents (var_a, var_b, human_label) in reading order v0 v1 v2 v3:
#   v0 (top-left)     | v1 (top-right)
#   v2 (bottom-left)  | v3 (bottom-right)
SUDOKU_CLAUSES: tuple[tuple[int, int, str], ...] = (
    (0, 1, "v0 != v1 (top row)"),
    (0, 2, "v0 != v2 (left column)"),
    (1, 3, "v1 != v3 (right column)"),
    (2, 3, "v2 != v3 (bottom row)"),
)


def check_sudoku_board(bitstring: str) -> dict[str, Any]:
    """Classically evaluate whether a 4-bit string satisfies all 2x2 Mini-Sudoku rules."""
    board = validate_target_bitstring(bitstring, 4)
    vals = [int(ch) for ch in board]

    clause_results: list[dict[str, Any]] = []
    for idx, (a, b, label) in enumerate(SUDOKU_CLAUSES):
        satisfied = vals[a] != vals[b]
        clause_results.append(
            {
                "clause_index": idx,
                "label": label,
                "xor_value": vals[a] ^ vals[b],
                "satisfied": bool(satisfied),
            }
        )

    is_valid = all(item["satisfied"] for item in clause_results)
    return {
        "bitstring": board,
        "grid": [[vals[0], vals[1]], [vals[2], vals[3]]],
        "variables": {"v0": vals[0], "v1": vals[1], "v2": vals[2], "v3": vals[3]},
        "clauses": clause_results,
        "satisfied_count": sum(1 for item in clause_results if item["satisfied"]),
        "is_valid": bool(is_valid),
    }


def find_valid_sudoku_boards_classically() -> dict[str, Any]:
    """Exhaustively check all 16 binary 2x2 configurations classically."""
    all_boards = generate_bitstrings(4)
    evaluations = [check_sudoku_board(board) for board in all_boards]
    valid = tuple(item["bitstring"] for item in evaluations if item["is_valid"])
    invalid = tuple(item["bitstring"] for item in evaluations if not item["is_valid"])
    return {
        "total_boards": len(all_boards),
        "valid_boards": valid,
        "invalid_boards": invalid,
        "evaluations": evaluations,
    }


def create_sudoku_oracle(
    *,
    prepare_output_ancilla: bool = True,
    as_gate: bool = False,
    name: str = "MiniSudokuOracle",
) -> QuantumCircuit | Gate:
    """Create the 9-qubit 2x2 Mini-Sudoku phase oracle.

    Registers:
        - ``v`` (4 qubits): variable qubits representing ``(v3, v2, v1, v0)`` in Qiskit
          little-endian order so measurement bitstrings ``"v0v1v2v3"`` map directly
          to ``v[3]=v0, v[2]=v1, v[1]=v2, v[0]=v3``.
        - ``c`` (4 qubits): clause scratch ancillas initialized to ``|0000>``.
        - ``out`` (1 qubit): output phase-kickback ancilla.

    Steps:
        1. Prepare ``out[0]`` into ``|-> = H X |0>`` (when ``prepare_output_ancilla=True``).
        2. Compute the four XOR inequality clauses ``c[k] = v_a XOR v_b`` using CNOTs.
        3. Apply multi-controlled X (``C^4 X``) controlled on ``c[0..3]`` targeting ``out[0]``
           to apply ``(-1)`` phase kickback iff all 4 clauses equal ``1``.
        4. Uncompute the four XOR clauses in reverse so ``c[0..3]`` return to ``|0000>``.
        5. Return ``out[0]`` to ``|0>`` via ``H`` then ``X`` (when ``prepare_output_ancilla=True``),
           ensuring all 5 scratch ancillas are cleanly unentangled for repeated Grover calls.
    """
    var_reg = QuantumRegister(4, "v")
    clause_reg = QuantumRegister(4, "c")
    out_reg = QuantumRegister(1, "out")
    qc = QuantumCircuit(var_reg, clause_reg, out_reg, name=name)

    # Map logical variables v0..v3 to Qiskit little-endian qubit indices [3, 2, 1, 0]
    var_qubit = {0: var_reg[3], 1: var_reg[2], 2: var_reg[1], 3: var_reg[0]}

    if prepare_output_ancilla:
        qc.x(out_reg[0])
        qc.h(out_reg[0])

    # Compute XOR clauses: c[k] ^= v_a ^ v_b
    for k, (a, b, _) in enumerate(SUDOKU_CLAUSES):
        qc.cx(var_qubit[a], clause_reg[k])
        qc.cx(var_qubit[b], clause_reg[k])

    # Phase kickback onto |-> when all 4 clauses are satisfied
    qc.mcx(list(clause_reg), out_reg[0])

    # Uncompute clause ancillas in reverse order
    for k in reversed(range(len(SUDOKU_CLAUSES))):
        a, b, _ = SUDOKU_CLAUSES[k]
        qc.cx(var_qubit[b], clause_reg[k])
        qc.cx(var_qubit[a], clause_reg[k])

    if prepare_output_ancilla:
        qc.h(out_reg[0])
        qc.x(out_reg[0])

    return qc.to_gate(label=name) if as_gate else qc


def verify_sudoku_oracle() -> dict[str, Any]:
    """Verify the Mini-Sudoku oracle against the classical checker via exact Statevector.

    Checks:
        1. All 5 ancillas (4 clause + 1 output) return to ``|00000>`` with unit probability.
        2. Exactly the classically valid boards (``0110`` and ``1001``) receive a ``-1`` phase.
        3. All 14 invalid boards retain a ``+1`` phase.
    """
    classical = find_valid_sudoku_boards_classically()
    expected_valid = set(classical["valid_boards"])

    var_reg = QuantumRegister(4, "v")
    clause_reg = QuantumRegister(4, "c")
    out_reg = QuantumRegister(1, "out")
    test_qc = QuantumCircuit(var_reg, clause_reg, out_reg, name="VerifyMiniSudokuOracle")

    test_qc.h(var_reg)
    test_qc.compose(create_sudoku_oracle(prepare_output_ancilla=True), qubits=test_qc.qubits, inplace=True)

    sv = Statevector.from_instruction(test_qc)
    full_amps = sv.data

    # Extract amplitudes in the |ancilla=00000> subspace (indices 0..15 in little-endian:
    # var qubits are qubits 0..3, ancillas are qubits 4..8 so ancillas=0 corresponds to idx < 16!)
    expected_amp = 1.0 / np.sqrt(16)
    var_amplitudes: dict[str, float] = {}
    ancilla_zero_prob = 0.0
    for idx in range(16):
        amp = complex(full_amps[idx])
        ancilla_zero_prob += float(abs(amp) ** 2)
        var_amplitudes[format(idx, "04b")] = float(amp.real)

    ancillas_uncomputed = bool(np.isclose(ancilla_zero_prob, 1.0, atol=1e-10))
    quantum_marked = tuple(
        board for board, amp in sorted(var_amplitudes.items()) if amp < 0
    )
    marked_exact = all(
        np.isclose(var_amplitudes[b], -expected_amp, atol=1e-10) for b in expected_valid
    )
    unmarked_exact = all(
        np.isclose(var_amplitudes[b], expected_amp, atol=1e-10)
        for b in var_amplitudes
        if b not in expected_valid
    )

    return {
        "classical_valid_boards": classical["valid_boards"],
        "quantum_marked_boards": quantum_marked,
        "ancilla_zero_probability": ancilla_zero_prob,
        "ancillas_uncomputed": ancillas_uncomputed,
        "marked_phases_inverted": bool(marked_exact),
        "unmarked_phases_unchanged": bool(unmarked_exact),
        "is_valid": bool(
            ancillas_uncomputed
            and marked_exact
            and unmarked_exact
            and set(quantum_marked) == expected_valid
        ),
        "amplitudes": var_amplitudes,
        "oracle_circuit": create_sudoku_oracle(prepare_output_ancilla=True),
    }
