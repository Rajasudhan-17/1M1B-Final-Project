"""Quantum circuit text and Matplotlib rendering helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from qiskit import QuantumCircuit


def render_circuit_text(qc: QuantumCircuit, *, decompose: bool = False, fold: int = 100) -> str:
    """Return a clean Unicode text drawing of a Qiskit circuit."""
    target = qc.decompose() if decompose else qc
    return str(target.draw(output="text", fold=fold))


def render_circuit_figure(
    qc: QuantumCircuit,
    *,
    decompose: bool = False,
    fold: int = 24,
    save_path: str | Path | None = None,
    dark_mode: bool = True,
) -> Figure:
    """Render a Qiskit circuit using the Matplotlib ('mpl') drawer.

    Args:
        qc: QuantumCircuit to render.
        decompose: Whether to decompose composite gates once before drawing.
        fold: Maximum gates per row before wrapping.
        save_path: Optional file path to save a high-DPI PNG image.
        dark_mode: Use a midnight-slate styling palette matching Quantum Search Lab.
    """
    target = qc.decompose() if decompose else qc

    style: dict[str, Any]
    if dark_mode:
        style = {
            "backgroundcolor": "#0F1424",
            "textcolor": "#E6ECFF",
            "linecolor": "#8B95B5",
            "creglinecolor": "#38BDF8",
            "gatetextcolor": "#F8FAFC",
            "gatefacecolor": "#4F46E5",
            "barrierfacecolor": "#334155",
            "displaycolor": {
                "h": ("#7C3AED", "#FFFFFF"),
                "x": ("#2563EB", "#FFFFFF"),
                "z": ("#0891B2", "#FFFFFF"),
                "cz": ("#0891B2", "#FFFFFF"),
                "cx": ("#0EA5E9", "#FFFFFF"),
                "mcx": ("#EC4899", "#FFFFFF"),
                "measure": ("#1E293B", "#38BDF8"),
            },
        }
    else:
        style = {"name": "iqp"}

    fig = target.draw(output="mpl", fold=fold, style=style)
    if save_path is not None:
        out = Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    return fig
