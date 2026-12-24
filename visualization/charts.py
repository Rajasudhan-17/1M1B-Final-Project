"""Interactive Plotly and static Matplotlib charts for Quantum Search Lab."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import numpy as np
import pandas as pd
import plotly.graph_objects as go


DARK_BG = "#0B1020"
SURFACE_BG = "#11182B"
GRID_COLOR = "rgba(148, 163, 184, 0.16)"
TEXT_COLOR = "#E2E8F0"
CYAN = "#22D3EE"
VIOLET = "#8B5CF6"
AMBER = "#F59E0B"
ROSE = "#F43F5E"
SLATE = "#64748B"


def plot_iteration_vs_probability_plotly(
    df: pd.DataFrame,
    optimal_iterations: int,
    *,
    title: str = "Target Probability vs. Grover Iterations",
) -> go.Figure:
    """Create an interactive Plotly chart comparing measured vs. theoretical probabilities."""
    fig = go.Figure()

    max_iter = int(df["iterations"].max()) if not df.empty else 0
    if max_iter > optimal_iterations:
        fig.add_vrect(
            x0=optimal_iterations + 0.5,
            x1=max_iter + 0.4,
            fillcolor="rgba(244, 63, 94, 0.10)",
            line_width=0,
            annotation_text="Overshooting Zone",
            annotation_position="top right",
            annotation_font_color=ROSE,
        )

    fig.add_trace(
        go.Scatter(
            x=df["iterations"],
            y=df["theoretical_probability"],
            mode="lines+markers",
            name="Theoretical sin²((2k+1)θ)",
            line=dict(color=VIOLET, width=2.5, dash="dash"),
            marker=dict(size=7, color=VIOLET),
            hovertemplate="Iterations: %{x}<br>Theory P: %{y:.4f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["iterations"],
            y=df["measured_probability"],
            mode="lines+markers",
            name="Measured (StatevectorSampler)",
            line=dict(color=CYAN, width=3),
            marker=dict(size=9, color=CYAN, line=dict(width=1.5, color="#0F172A")),
            hovertemplate="Iterations: %{x}<br>Measured P: %{y:.4f}<extra></extra>",
        )
    )

    fig.add_vline(
        x=optimal_iterations,
        line_width=2,
        line_dash="dot",
        line_color=AMBER,
        annotation_text=f"Optimal r* = {optimal_iterations}",
        annotation_position="top left",
        annotation_font_color=AMBER,
    )

    fig.update_layout(
        title=title,
        xaxis_title="Grover Iterations (r)",
        yaxis_title="Target State Probability",
        yaxis=dict(range=[0, 1.05], gridcolor=GRID_COLOR, tickformat=".0%"),
        xaxis=dict(dtick=1, gridcolor=GRID_COLOR),
        plot_bgcolor=SURFACE_BG,
        paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_COLOR),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=55, r=25, t=65, b=50),
    )
    return fig


def plot_iteration_vs_probability_mpl(
    df: pd.DataFrame,
    optimal_iterations: int,
    *,
    title: str = "Grover Amplitude Amplification & Overshooting",
    save_path: str | Path | None = None,
) -> Figure:
    """Create a Matplotlib chart of target probability vs. Grover iterations."""
    fig, ax = plt.subplots(figsize=(8.5, 4.8), facecolor=DARK_BG)
    ax.set_facecolor(SURFACE_BG)

    x = df["iterations"].to_numpy()
    y_theory = df["theoretical_probability"].to_numpy()
    y_meas = df["measured_probability"].to_numpy()

    if len(x) and x.max() > optimal_iterations:
        ax.axvspan(
            optimal_iterations + 0.5,
            x.max() + 0.35,
            color=ROSE,
            alpha=0.12,
            label="Overshooting Zone",
        )

    ax.plot(x, y_theory, linestyle="--", marker="s", color=VIOLET, linewidth=2.0, label="Theoretical P(k)")
    ax.plot(x, y_meas, linestyle="-", marker="o", color=CYAN, linewidth=2.5, markersize=7, label="Measured (Sampler)")
    ax.axvline(optimal_iterations, color=AMBER, linestyle=":", linewidth=2.0, label=f"Optimal r* = {optimal_iterations}")

    for xi, yi in zip(x, y_meas):
        ax.annotate(f"{yi:.1%}", (xi, yi), textcoords="offset points", xytext=(0, 8), ha="center", color=TEXT_COLOR, fontsize=8.5)

    ax.set_title(title, color=TEXT_COLOR, fontsize=12, pad=12, fontweight="bold")
    ax.set_xlabel("Grover Iterations (r)", color=TEXT_COLOR)
    ax.set_ylabel("Target Measurement Probability", color=TEXT_COLOR)
    ax.set_ylim(0, 1.08)
    ax.set_xticks(x)
    ax.tick_params(colors=TEXT_COLOR)
    ax.grid(color="#334155", alpha=0.4, linestyle="--")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.legend(facecolor=DARK_BG, edgecolor="#334155", labelcolor=TEXT_COLOR)
    fig.tight_layout()

    if save_path is not None:
        out = Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    return fig


def plot_amplitude_comparison_plotly(
    amplitudes: dict[str, float],
    targets: Sequence[str],
    *,
    title: str = "Quantum State Amplitudes",
    show_mean: bool = True,
) -> go.Figure:
    """Plot signed real statevector amplitudes, highlighting marked targets and mean."""
    states = list(amplitudes.keys())
    vals = [amplitudes[s] for s in states]
    target_set = set(targets)
    colors = [CYAN if s in target_set else VIOLET for s in states]

    fig = go.Figure(
        data=[
            go.Bar(
                x=states,
                y=vals,
                marker_color=colors,
                hovertemplate="State |%{x}⟩<br>Amplitude: %{y:+.4f}<extra></extra>",
            )
        ]
    )

    if show_mean and vals:
        mean_amp = float(np.mean(vals))
        fig.add_hline(
            y=mean_amp,
            line_dash="dash",
            line_color=AMBER,
            annotation_text=f"Mean μ = {mean_amp:+.4f}",
            annotation_position="top right",
            annotation_font_color=AMBER,
        )

    fig.update_layout(
        title=title,
        xaxis_title="Computational Basis State",
        yaxis_title="Signed Amplitude",
        yaxis=dict(range=[-1.05, 1.05], gridcolor=GRID_COLOR),
        xaxis=dict(gridcolor=GRID_COLOR),
        plot_bgcolor=SURFACE_BG,
        paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_COLOR),
        margin=dict(l=55, r=25, t=55, b=50),
    )
    return fig


def plot_amplitude_comparison_mpl(
    amplitudes: dict[str, float],
    targets: Sequence[str],
    *,
    title: str = "Quantum State Amplitudes",
    show_mean: bool = True,
    save_path: str | Path | None = None,
) -> Figure:
    """Create a Matplotlib signed-amplitude bar plot."""
    states = list(amplitudes.keys())
    vals = [amplitudes[s] for s in states]
    target_set = set(targets)
    colors = [CYAN if s in target_set else VIOLET for s in states]

    fig, ax = plt.subplots(figsize=(9, 4.2), facecolor=DARK_BG)
    ax.set_facecolor(SURFACE_BG)
    ax.bar(states, vals, color=colors, edgecolor="#0F172A", linewidth=0.7)
    ax.axhline(0.0, color="#94A3B8", linewidth=0.9)

    if show_mean and vals:
        mean_amp = float(np.mean(vals))
        ax.axhline(mean_amp, color=AMBER, linestyle="--", linewidth=1.8, label=f"Mean μ = {mean_amp:+.4f}")
        ax.legend(facecolor=DARK_BG, edgecolor="#334155", labelcolor=TEXT_COLOR)

    ax.set_title(title, color=TEXT_COLOR, fontsize=11.5, fontweight="bold")
    ax.set_xlabel("Computational Basis State", color=TEXT_COLOR)
    ax.set_ylabel("Amplitude", color=TEXT_COLOR)
    ax.set_ylim(-1.05, 1.05)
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


def plot_classical_vs_quantum_queries_plotly(
    df: pd.DataFrame,
    *,
    title: str = "Classical vs. Grover Oracle Query Scaling",
) -> go.Figure:
    """Create an interactive Plotly chart comparing classical and quantum query counts."""
    fig = go.Figure()
    x_labels = [f"n={int(n)} (N={int(N)})" for n, N in zip(df["num_qubits"], df["search_space_size"])]

    fig.add_trace(
        go.Bar(
            x=x_labels,
            y=df["classical_worst_queries"],
            name="Classical Worst-Case O(N)",
            marker_color=ROSE,
        )
    )
    fig.add_trace(
        go.Bar(
            x=x_labels,
            y=df["classical_avg_queries"],
            name="Classical Average (N+1)/2",
            marker_color=VIOLET,
        )
    )
    fig.add_trace(
        go.Bar(
            x=x_labels,
            y=df["quantum_oracle_queries"],
            name="Grover Oracle Queries O(√N)",
            marker_color=CYAN,
        )
    )

    fig.update_layout(
        title=title,
        barmode="group",
        xaxis_title="Search Space Size",
        yaxis_title="Oracle Queries (per run)",
        yaxis=dict(gridcolor=GRID_COLOR),
        xaxis=dict(gridcolor=GRID_COLOR),
        plot_bgcolor=SURFACE_BG,
        paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_COLOR),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=55, r=25, t=65, b=50),
    )
    return fig


def plot_classical_vs_quantum_queries_mpl(
    df: pd.DataFrame,
    *,
    title: str = "Classical vs. Grover Oracle Queries",
    save_path: str | Path | None = None,
) -> Figure:
    """Create a Matplotlib grouped bar/line comparison of classical vs. quantum queries."""
    fig, ax = plt.subplots(figsize=(8.8, 4.8), facecolor=DARK_BG)
    ax.set_facecolor(SURFACE_BG)

    x = np.arange(len(df))
    labels = [f"n={int(n)}\n(N={int(N)})" for n, N in zip(df["num_qubits"], df["search_space_size"])]
    width = 0.26

    ax.bar(x - width, df["classical_worst_queries"], width, label="Classical Worst O(N)", color=ROSE)
    ax.bar(x, df["classical_avg_queries"], width, label="Classical Avg (N+1)/2", color=VIOLET)
    ax.bar(x + width, df["quantum_oracle_queries"], width, label="Grover Queries O(√N)", color=CYAN)

    for idx, q_val in enumerate(df["quantum_oracle_queries"]):
        ax.annotate(f"{int(q_val)}", (x[idx] + width, q_val), textcoords="offset points", xytext=(0, 4), ha="center", color=CYAN, fontsize=8.5, fontweight="bold")

    ax.set_title(title, color=TEXT_COLOR, fontsize=12, fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Oracle Queries per Run", color=TEXT_COLOR)
    ax.tick_params(colors=TEXT_COLOR)
    ax.grid(axis="y", color="#334155", alpha=0.4, linestyle="--")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.legend(facecolor=DARK_BG, edgecolor="#334155", labelcolor=TEXT_COLOR)
    fig.tight_layout()

    if save_path is not None:
        out = Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    return fig


def plot_circuit_metrics_scaling_plotly(
    df: pd.DataFrame,
    *,
    title: str = "Circuit Depth & Transpiled CX Gate Scaling",
) -> go.Figure:
    """Create a Plotly line chart showing logical depth, transpiled depth, and CX count."""
    fig = go.Figure()
    x_vals = df["num_qubits"]

    fig.add_trace(
        go.Scatter(x=x_vals, y=df["circuit_depth"], mode="lines+markers", name="Logical Circuit Depth", line=dict(color=CYAN, width=2.5))
    )
    fig.add_trace(
        go.Scatter(x=x_vals, y=df["transpiled_depth"], mode="lines+markers", name="Transpiled Depth (u, cx)", line=dict(color=VIOLET, width=2.5))
    )
    fig.add_trace(
        go.Scatter(x=x_vals, y=df["transpiled_cx_count"], mode="lines+markers", name="Transpiled CX Gates", line=dict(color=AMBER, width=2.5, dash="dash"))
    )

    fig.update_layout(
        title=title,
        xaxis_title="Search Qubits (n)",
        yaxis_title="Count / Depth",
        xaxis=dict(dtick=1, gridcolor=GRID_COLOR),
        yaxis=dict(gridcolor=GRID_COLOR),
        plot_bgcolor=SURFACE_BG,
        paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_COLOR),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=55, r=25, t=65, b=50),
    )
    return fig


def plot_circuit_metrics_scaling_mpl(
    df: pd.DataFrame,
    *,
    title: str = "Grover Circuit Depth & Transpiled CX Scaling",
    save_path: str | Path | None = None,
) -> Figure:
    """Create a Matplotlib chart of logical depth, transpiled depth, and CX gates."""
    fig, ax = plt.subplots(figsize=(8.5, 4.6), facecolor=DARK_BG)
    ax.set_facecolor(SURFACE_BG)

    x = df["num_qubits"]
    ax.plot(x, df["circuit_depth"], marker="o", color=CYAN, linewidth=2.2, label="Logical Circuit Depth")
    ax.plot(x, df["transpiled_depth"], marker="s", color=VIOLET, linewidth=2.2, label="Transpiled Depth (u, cx)")
    ax.plot(x, df["transpiled_cx_count"], marker="^", linestyle="--", color=AMBER, linewidth=2.2, label="Transpiled CX Gates")

    ax.set_title(title, color=TEXT_COLOR, fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Search Qubits (n)", color=TEXT_COLOR)
    ax.set_ylabel("Depth / Gate Count", color=TEXT_COLOR)
    ax.set_xticks(x)
    ax.tick_params(colors=TEXT_COLOR)
    ax.grid(color="#334155", alpha=0.4, linestyle="--")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.legend(facecolor=DARK_BG, edgecolor="#334155", labelcolor=TEXT_COLOR)
    fig.tight_layout()

    if save_path is not None:
        out = Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    return fig


def plot_ideal_vs_noisy_plotly(
    ideal_probs: dict[str, float],
    noisy_probs: dict[str, float],
    targets: Sequence[str],
    *,
    title: str = "Ideal vs. Noisy Measurement Distribution",
) -> go.Figure:
    """Create a grouped Plotly bar chart comparing ideal vs. Aer noisy distributions."""
    states = sorted(ideal_probs.keys())
    fig = go.Figure(
        data=[
            go.Bar(
                x=states,
                y=[ideal_probs[s] for s in states],
                name="Ideal (StatevectorSampler)",
                marker_color=CYAN,
            ),
            go.Bar(
                x=states,
                y=[noisy_probs[s] for s in states],
                name="Noisy (AerSimulator)",
                marker_color=ROSE,
            ),
        ]
    )
    target_note = ", ".join(targets)
    fig.update_layout(
        title=f"{title} (Valid: {target_note})",
        barmode="group",
        xaxis_title="Computational Basis State",
        yaxis_title="Probability",
        yaxis=dict(range=[0, 1.05], gridcolor=GRID_COLOR, tickformat=".0%"),
        xaxis=dict(gridcolor=GRID_COLOR),
        plot_bgcolor=SURFACE_BG,
        paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_COLOR),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=55, r=25, t=65, b=50),
    )
    return fig


def plot_ideal_vs_noisy_mpl(
    ideal_probs: dict[str, float],
    noisy_probs: dict[str, float],
    targets: Sequence[str],
    *,
    title: str = "Ideal vs. Noisy Measurement Distribution",
    save_path: str | Path | None = None,
) -> Figure:
    """Create a Matplotlib grouped comparison of ideal vs. noisy state probabilities."""
    states = sorted(ideal_probs.keys())
    x = np.arange(len(states))
    width = 0.38

    fig, ax = plt.subplots(figsize=(9.5, 4.6), facecolor=DARK_BG)
    ax.set_facecolor(SURFACE_BG)
    ax.bar(x - width / 2, [ideal_probs[s] for s in states], width, label="Ideal (StatevectorSampler)", color=CYAN)
    ax.bar(x + width / 2, [noisy_probs[s] for s in states], width, label="Noisy (AerSimulator)", color=ROSE)

    target_set = set(targets)
    for idx, s in enumerate(states):
        if s in target_set:
            ax.get_xticklabels()
    ax.set_xticks(x)
    ax.set_xticklabels(states, rotation=45)
    for tick, s in zip(ax.get_xticklabels(), states):
        tick.set_color(CYAN if s in target_set else TEXT_COLOR)
        if s in target_set:
            tick.set_fontweight("bold")

    ax.set_title(title, color=TEXT_COLOR, fontsize=11.5, fontweight="bold", pad=12)
    ax.set_xlabel("Computational Basis State (valid states highlighted in cyan)", color=TEXT_COLOR)
    ax.set_ylabel("Probability", color=TEXT_COLOR)
    ax.set_ylim(0, 1.05)
    ax.tick_params(axis="y", colors=TEXT_COLOR)
    ax.grid(axis="y", color="#334155", alpha=0.4, linestyle="--")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.legend(facecolor=DARK_BG, edgecolor="#334155", labelcolor=TEXT_COLOR)
    fig.tight_layout()

    if save_path is not None:
        out = Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    return fig


def plot_noise_sweep_plotly(
    df: pd.DataFrame,
    *,
    title: str = "Valid Solution Probability vs. Two-Qubit Depolarizing Error",
) -> go.Figure:
    """Create a Plotly line chart showing probability degradation across CX error rates."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["two_qubit_error"] * 100,
            y=df["grover_valid_prob"],
            mode="lines+markers",
            name=f"Simple Grover (n=4, r=3, CX={int(df['grover_cx_count'].iloc[0])})",
            line=dict(color=CYAN, width=2.8),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["two_qubit_error"] * 100,
            y=df["sudoku_valid_prob"],
            mode="lines+markers",
            name=f"Mini-Sudoku (9q, r=2, CX={int(df['sudoku_cx_count'].iloc[0])})",
            line=dict(color=VIOLET, width=2.8),
        )
    )
    fig.add_vline(
        x=2.0,
        line_dash="dot",
        line_color=AMBER,
        annotation_text="2.0% Reference",
        annotation_position="top right",
        annotation_font_color=AMBER,
    )
    fig.update_layout(
        title=title,
        xaxis_title="Two-Qubit Depolarizing Error Rate (%)",
        yaxis_title="Valid Solution Probability",
        yaxis=dict(range=[0, 1.05], gridcolor=GRID_COLOR, tickformat=".0%"),
        xaxis=dict(gridcolor=GRID_COLOR),
        plot_bgcolor=SURFACE_BG,
        paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_COLOR),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=55, r=25, t=65, b=50),
    )
    return fig


def plot_noise_sweep_mpl(
    df: pd.DataFrame,
    *,
    title: str = "Solution Probability vs. Two-Qubit Depolarizing Error",
    save_path: str | Path | None = None,
) -> Figure:
    """Create a Matplotlib chart of probability degradation across two-qubit error rates."""
    fig, ax = plt.subplots(figsize=(8.6, 4.6), facecolor=DARK_BG)
    ax.set_facecolor(SURFACE_BG)

    x_pct = df["two_qubit_error"] * 100.0
    ax.plot(x_pct, df["grover_valid_prob"], marker="o", color=CYAN, linewidth=2.4, label=f"Simple Grover (CX={int(df['grover_cx_count'].iloc[0])})")
    ax.plot(x_pct, df["sudoku_valid_prob"], marker="s", color=VIOLET, linewidth=2.4, label=f"Mini-Sudoku (CX={int(df['sudoku_cx_count'].iloc[0])})")
    ax.axvline(2.0, color=AMBER, linestyle=":", linewidth=2.0, label="2.0% Reference Error")

    ax.set_title(title, color=TEXT_COLOR, fontsize=11.5, fontweight="bold", pad=12)
    ax.set_xlabel("Two-Qubit Depolarizing Error Rate (%)", color=TEXT_COLOR)
    ax.set_ylabel("Valid Solution Probability", color=TEXT_COLOR)
    ax.set_ylim(0, 1.05)
    ax.tick_params(colors=TEXT_COLOR)
    ax.grid(color="#334155", alpha=0.4, linestyle="--")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.legend(facecolor=DARK_BG, edgecolor="#334155", labelcolor=TEXT_COLOR)
    fig.tight_layout()

    if save_path is not None:
        out = Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    return fig


