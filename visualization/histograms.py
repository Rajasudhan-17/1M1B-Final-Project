"""Measurement count and probability histograms in Plotly and Matplotlib."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import plotly.graph_objects as go

from visualization.charts import CYAN, DARK_BG, GRID_COLOR, SLATE, SURFACE_BG, TEXT_COLOR


def plot_measurement_histogram_plotly(
    distribution: dict[str, int | float],
    targets: Sequence[str] = (),
    *,
    title: str = "Measurement Distribution",
    is_probability: bool = True,
) -> go.Figure:
    """Create a Plotly histogram highlighting marked target states."""
    states = sorted(distribution.keys())
    values = [float(distribution[s]) for s in states]
    target_set = set(targets)
    colors = [CYAN if s in target_set else SLATE for s in states]

    y_label = "Probability" if is_probability else "Counts"
    hover_fmt = "%{y:.4f}" if is_probability else "%{y:.0f}"

    fig = go.Figure(
        data=[
            go.Bar(
                x=states,
                y=values,
                marker_color=colors,
                hovertemplate=f"State |%{{x}}⟩<br>{y_label}: {hover_fmt}<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title=title,
        xaxis_title="Measured Bitstring",
        yaxis_title=y_label,
        yaxis=dict(
            range=[0, 1.05] if is_probability else None,
            gridcolor=GRID_COLOR,
            tickformat=".0%" if is_probability else None,
        ),
        xaxis=dict(gridcolor=GRID_COLOR),
        plot_bgcolor=SURFACE_BG,
        paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_COLOR),
        margin=dict(l=55, r=25, t=55, b=50),
    )
    return fig


def plot_measurement_histogram_mpl(
    distribution: dict[str, int | float],
    targets: Sequence[str] = (),
    *,
    title: str = "Measurement Distribution",
    is_probability: bool = True,
    save_path: str | Path | None = None,
) -> Figure:
    """Create a Matplotlib histogram highlighting marked target states."""
    states = sorted(distribution.keys())
    values = [float(distribution[s]) for s in states]
    target_set = set(targets)
    colors = [CYAN if s in target_set else SLATE for s in states]

    fig, ax = plt.subplots(figsize=(9, 4.4), facecolor=DARK_BG)
    ax.set_facecolor(SURFACE_BG)
    bars = ax.bar(states, values, color=colors, edgecolor="#0F172A", linewidth=0.7)

    for state, bar, val in zip(states, bars, values):
        if state in target_set or val > 0.1:
            label = f"{val:.1%}" if is_probability else f"{int(val)}"
            ax.annotate(
                label,
                (bar.get_x() + bar.get_width() / 2, val),
                textcoords="offset points",
                xytext=(0, 5),
                ha="center",
                color=CYAN if state in target_set else TEXT_COLOR,
                fontsize=8,
                fontweight="bold" if state in target_set else "normal",
            )

    ax.set_title(title, color=TEXT_COLOR, fontsize=11.5, fontweight="bold")
    ax.set_xlabel("Measured Bitstring", color=TEXT_COLOR)
    ax.set_ylabel("Measurement Probability" if is_probability else "Measurement Counts", color=TEXT_COLOR)
    if is_probability:
        ax.set_ylim(0, 1.08)
    ax.tick_params(axis="x", rotation=45, colors=TEXT_COLOR)
    ax.tick_params(axis="y", colors=TEXT_COLOR)
    ax.grid(axis="y", color="#334155", alpha=0.4, linestyle="--")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    fig.tight_layout()

    if save_path is not None:
        out = Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    return fig
