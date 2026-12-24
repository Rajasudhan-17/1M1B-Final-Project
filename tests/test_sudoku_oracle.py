"""Phase 5 tests: Mini-Sudoku classical checker, quantum oracle marking, and uncomputation."""

from __future__ import annotations

import math
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Gate
from qiskit.quantum_info import Statevector

from quantum.sudoku_oracle import (
    check_sudoku_board,
    create_sudoku_oracle,
    find_valid_sudoku_boards_classically,
    verify_sudoku_oracle,
)


def test_classical_sudoku_checker_finds_exact_solutions() -> None:
    classical = find_valid_sudoku_boards_classically()
    assert classical["total_boards"] == 16
    assert classical["valid_boards"] == ("0110", "1001")
    assert len(classical["invalid_boards"]) == 14

    valid_detail = check_sudoku_board("0110")
    assert valid_detail["is_valid"] is True
    assert valid_detail["satisfied_count"] == 4
    assert valid_detail["grid"] == [[0, 1], [1, 0]]

    invalid_detail = check_sudoku_board("0100")
    assert invalid_detail["is_valid"] is False
    assert invalid_detail["satisfied_count"] < 4


def test_sudoku_oracle_phase_marking_and_ancilla_uncomputation() -> None:
    verification = verify_sudoku_oracle()

    assert verification["classical_valid_boards"] == ("0110", "1001")
    assert verification["quantum_marked_boards"] == ("0110", "1001")
    assert math.isclose(verification["ancilla_zero_probability"], 1.0, abs_tol=1e-10)
    assert verification["ancillas_uncomputed"] is True
    assert verification["marked_phases_inverted"] is True
    assert verification["unmarked_phases_unchanged"] is True
    assert verification["is_valid"] is True


def test_sudoku_oracle_basis_state_roundtrip_and_gate() -> None:
    oracle = create_sudoku_oracle(prepare_output_ancilla=True)
    assert oracle.num_qubits == 9

    gate = create_sudoku_oracle(as_gate=True)
    assert isinstance(gate, Gate)
    assert gate.num_qubits == 9

    # Verify on an invalid basis state |0100>|00000> -> +|0100>|00000>
    # and on valid basis state |1001>|00000> -> -|1001>|00000>
    for bitstring, expected_sign in [("0100", 1.0), ("1001", -1.0), ("0110", -1.0), ("1111", 1.0)]:
        qc = QuantumCircuit(9)
        for idx, bit in enumerate(reversed(bitstring)):
            if bit == "1":
                qc.x(idx)
        qc.compose(oracle, qubits=range(9), inplace=True)
        sv = Statevector.from_instruction(qc)
        basis_idx = int(bitstring, 2)  # ancillas=0 -> upper 5 bits are 0
        assert np.isclose(sv.data[basis_idx].real, expected_sign, atol=1e-10)
        assert np.isclose(sv.data[basis_idx].imag, 0.0, atol=1e-10)
