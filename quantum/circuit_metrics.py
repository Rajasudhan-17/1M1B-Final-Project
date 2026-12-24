"""Circuit metrics extraction for raw and decomposed Qiskit circuits."""

from __future__ import annotations

from typing import Any

from qiskit import QuantumCircuit, transpile


def extract_circuit_metrics(qc: QuantumCircuit, *, include_transpiled: bool = False) -> dict[str, Any]:
    """Extract structural metrics from a Qiskit ``QuantumCircuit``.

    Args:
        qc: Quantum circuit to inspect.
        include_transpiled: If True, also compute metrics after transpiling into
            basic single-qubit and two-qubit (``cx``) basis gates.
    """
    raw_ops = {str(op): int(count) for op, count in qc.count_ops().items()}
    non_barrier_gates = sum(count for op, count in raw_ops.items() if op != "barrier")
    two_qubit_ops = sum(
        1 for inst in qc.data if len(inst.qubits) == 2 and inst.operation.name != "barrier"
    )
    multi_qubit_ops = sum(
        1 for inst in qc.data if len(inst.qubits) >= 3 and inst.operation.name != "barrier"
    )

    metrics: dict[str, Any] = {
        "name": qc.name,
        "num_qubits": qc.num_qubits,
        "num_clbits": qc.num_clbits,
        "depth": int(qc.depth()),
        "size": int(qc.size()),
        "gate_count": int(non_barrier_gates),
        "operation_counts": raw_ops,
        "two_qubit_gate_count": int(two_qubit_ops),
        "multi_qubit_gate_count": int(multi_qubit_ops),
    }

    if include_transpiled:
        decomposed = transpile(qc, basis_gates=["u", "cx"], optimization_level=1)
        t_ops = {str(op): int(count) for op, count in decomposed.count_ops().items()}
        metrics["transpiled_depth"] = int(decomposed.depth())
        metrics["transpiled_gate_count"] = int(
            sum(count for op, count in t_ops.items() if op != "barrier")
        )
        metrics["transpiled_cx_count"] = int(t_ops.get("cx", 0))
        metrics["transpiled_operation_counts"] = t_ops

    return metrics
