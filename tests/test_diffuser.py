"""Phase 2 tests: Grover diffusion operator unitary and Statevector inversion checks."""

from __future__ import annotations

import math
import matplotlib.pyplot as plt
import pytest
from qiskit.circuit import Gate

from quantum.diffuser import create_diffuser, verify_diffuser
from visualization.circuit_viewer import render_circuit_figure, render_circuit_text


@pytest.mark.parametrize(
    "n,sample_target",
    [(2, "10"), (3, "101"), (4, "1011"), (5, "10110")],
)
def test_diffuser_unitary_and_inversion_about_mean(n: int, sample_target: str) -> None:
    result = verify_diffuser(n, sample_target=sample_target)

    assert result["unitary_matches_exact"] is True
    assert result["inversion_about_mean_matches"] is True
    assert result["is_valid"] is True

    # After 1 oracle + 1 diffuser on 4 qubits with M=1, theoretical probability is (47/64)?
    # Check exact analytical amplitude after 1 iteration:
    # sin(3*theta) where sin(theta) = 1/sqrt(N): 3*(1/sqrt(N)) - 4*(1/N)*(1/sqrt(N))
    N = 1 << n
    expected_amp = (3 * N - 4) / (N * math.sqrt(N))
    assert math.isclose(result["target_amplitude_after"], expected_amp, abs_tol=1e-10)
    assert result["metrics"]["depth"] > 0
    assert result["metrics"]["gate_count"] > 0
    assert result["metrics"]["transpiled_cx_count"] >= 1


def test_diffuser_as_gate_and_visualization() -> None:
    gate = create_diffuser(4, as_gate=True)
    assert isinstance(gate, Gate)
    assert gate.num_qubits == 4

    circuit = create_diffuser(4)
    text = render_circuit_text(circuit)
    assert "q_3" in text

    fig = render_circuit_figure(circuit)
    assert fig is not None
    plt.close(fig)
