"""Phase 2 tests: phase oracle construction, bit ordering, and Statevector verification."""

from __future__ import annotations

import math
import matplotlib.pyplot as plt
import pytest
from qiskit.circuit import Gate

from quantum.phase_oracle import (
    create_multi_target_oracle,
    create_target_oracle,
    verify_phase_oracle,
)
from visualization.circuit_viewer import render_circuit_figure, render_circuit_text


@pytest.mark.parametrize(
    "target",
    ["01", "10", "010", "101", "1011", "0100", "0000", "1111"],
)
def test_target_oracle_marks_only_target_bitstring(target: str) -> None:
    oracle = create_target_oracle(target)
    verification = verify_phase_oracle(oracle, target)

    n = len(target)
    expected_amp = 1.0 / math.sqrt(1 << n)

    assert verification["is_valid"] is True
    assert verification["marked_phases_inverted"] is True
    assert verification["unmarked_phases_unchanged"] is True
    assert verification["probabilities_remain_uniform"] is True

    # Explicitly check exact little-endian bit ordering on non-palindromic targets
    for state, amp in verification["amplitudes"].items():
        if state == target:
            assert math.isclose(amp, -expected_amp, abs_tol=1e-10)
        else:
            assert math.isclose(amp, expected_amp, abs_tol=1e-10)


def test_multi_target_oracle_marks_multiple_states() -> None:
    targets = ["0110", "1001"]
    oracle = create_multi_target_oracle(targets)
    verification = verify_phase_oracle(oracle, targets)

    assert verification["is_valid"] is True
    assert verification["marked_phases_inverted"] is True
    assert verification["unmarked_phases_unchanged"] is True
    assert verification["probabilities_remain_uniform"] is True


def test_oracle_as_gate_and_visualization() -> None:
    gate = create_target_oracle("1011", as_gate=True)
    assert isinstance(gate, Gate)
    assert gate.num_qubits == 4

    circuit = create_target_oracle("1011")
    text = render_circuit_text(circuit)
    assert "q_0" in text

    fig = render_circuit_figure(circuit)
    assert fig is not None
    plt.close(fig)


def test_oracle_rejects_invalid_input() -> None:
    with pytest.raises(ValueError):
        create_target_oracle("1021")
    with pytest.raises(ValueError):
        create_target_oracle("")
    with pytest.raises(TypeError):
        create_target_oracle(1011)  # type: ignore[arg-type]
