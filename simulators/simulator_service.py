"""Unified simulator service comparing ideal vs. noisy circuit execution."""

from __future__ import annotations

from typing import Any, Sequence

from qiskit import QuantumCircuit

from config import DEFAULT_SEED, DEFAULT_SHOTS, DEFAULT_TWO_QUBIT_DEPOLARIZING_ERROR
from quantum.circuit_metrics import extract_circuit_metrics
from quantum.search_space import validate_targets
from simulators.ideal_simulator import run_ideal_sampler, run_statevector_simulation
from simulators.noisy_simulator import run_noisy_aer_simulation


def run_ideal_vs_noisy(
    qc: QuantumCircuit,
    *,
    num_search_qubits: int,
    target_states: str | Sequence[str],
    two_qubit_error: float = DEFAULT_TWO_QUBIT_DEPOLARIZING_ERROR,
    single_qubit_error: float = 0.0,
    readout_error: float = 0.0,
    shots: int = DEFAULT_SHOTS,
    seed: int | None = DEFAULT_SEED,
) -> dict[str, Any]:
    """Execute the same circuit on ideal ``StatevectorSampler`` and noisy ``AerSimulator``."""
    targets = validate_targets(target_states, num_search_qubits)
    all_states = [format(idx, f"0{num_search_qubits}b") for idx in range(1 << num_search_qubits)]

    ideal_raw = run_ideal_sampler(qc, shots=shots, seed=seed, register_name="meas")
    ideal_counts = {s: int(ideal_raw.get(s, 0)) for s in all_states}
    ideal_probs = {s: c / shots for s, c in ideal_counts.items()}
    sv_probs = run_statevector_simulation(qc, num_search_qubits=num_search_qubits)["probabilities"]

    noisy_res = run_noisy_aer_simulation(
        qc,
        num_search_qubits=num_search_qubits,
        two_qubit_error=two_qubit_error,
        single_qubit_error=single_qubit_error,
        readout_error=readout_error,
        shots=shots,
        seed=seed,
    )
    noisy_probs = noisy_res["probabilities"]

    ideal_target_prob = float(sum(ideal_probs[t] for t in targets))
    noisy_target_prob = float(sum(noisy_probs[t] for t in targets))
    sv_target_prob = float(sum(sv_probs[t] for t in targets))

    # Total variation distance: 0.5 * sum |p_ideal(x) - p_noisy(x)|
    tvd = 0.5 * sum(abs(ideal_probs[s] - noisy_probs[s]) for s in all_states)

    top_ideal = sorted(ideal_probs.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    top_noisy = sorted(noisy_probs.items(), key=lambda kv: (-kv[1], kv[0]))[:5]

    return {
        "num_search_qubits": num_search_qubits,
        "total_qubits": qc.num_qubits,
        "targets": targets,
        "shots": shots,
        "two_qubit_error": two_qubit_error,
        "single_qubit_error": single_qubit_error,
        "readout_error": readout_error,
        "ideal_counts": ideal_counts,
        "ideal_probabilities": ideal_probs,
        "statevector_probabilities": sv_probs,
        "noisy_counts": noisy_res["counts"],
        "noisy_probabilities": noisy_probs,
        "ideal_target_probability": ideal_target_prob,
        "statevector_target_probability": sv_target_prob,
        "noisy_target_probability": noisy_target_prob,
        "probability_degradation": ideal_target_prob - noisy_target_prob,
        "relative_retention": (noisy_target_prob / ideal_target_prob) if ideal_target_prob > 0 else 0.0,
        "total_variation_distance": float(tvd),
        "top_ideal_states": top_ideal,
        "top_noisy_states": top_noisy,
        "logical_metrics": extract_circuit_metrics(qc, include_transpiled=False),
        "transpiled_depth": noisy_res["transpiled_depth"],
        "transpiled_gate_count": noisy_res["transpiled_gate_count"],
        "transpiled_cx_count": noisy_res["transpiled_cx_count"],
        "noise_applied_to_circuit": noisy_res["noise_applied_to_circuit"],
        "noisy_instructions": noisy_res["noisy_instructions"],
    }
