"""2x2 Mini-Sudoku board formatting and Matplotlib / Plotly / HTML visualizers."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch
import plotly.graph_objects as go

from quantum.sudoku_oracle import check_sudoku_board
from visualization.charts import CYAN, DARK_BG, ROSE, SURFACE_BG, TEXT_COLOR, VIOLET


def format_sudoku_grid_text(bitstring: str) -> str:
    """Return a clean text 2x2 grid representation for a 4-bit Mini-Sudoku board."""
    info = check_sudoku_board(bitstring)
    g = info["grid"]
    status = "VALID" if info["is_valid"] else f"INVALID ({info['satisfied_count']}/4 rules)"
    return (
        f"+---+---+\n"
        f"| {g[0][0]} | {g[0][1]} |  Board: {bitstring}\n"
        f"+---+---+  Status: {status}\n"
        f"| {g[1][0]} | {g[1][1]} |\n"
        f"+---+---+"
    )


def plot_sudoku_board_mpl(
    bitstring: str,
    *,
    probability: float | None = None,
    title: str | None = None,
    save_path: str | Path | None = None,
) -> Figure:
    """Render a 2x2 Mini-Sudoku board as a Matplotlib figure."""
    info = check_sudoku_board(bitstring)
    g = info["grid"]
    is_valid = info["is_valid"]
    accent = CYAN if is_valid else ROSE

    fig, ax = plt.subplots(figsize=(3.4, 3.6), facecolor=DARK_BG)
    ax.set_facecolor(DARK_BG)
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.axis("off")

    cell_labels = [["v0", "v1"], ["v2", "v3"]]
    for row in range(2):
        for col in range(2):
            val = g[row][col]
            y = 1 - row
            fill = "#16243D" if val == 1 else "#1E1B3A"
            rect = FancyBboxPatch(
                (col + 0.06, y + 0.06),
                0.88,
                0.88,
                boxstyle="round,pad=0.02,rounding_size=0.1",
                facecolor=fill,
                edgecolor=accent if is_valid else "#475569",
                linewidth=2.0,
            )
            ax.add_patch(rect)
            ax.text(
                col + 0.16,
                y + 0.80,
                cell_labels[row][col],
                color="#94A3B8",
                fontsize=8.5,
                ha="left",
                va="top",
            )
            ax.text(
                col + 0.50,
                y + 0.46,
                str(val),
                color=CYAN if val == 1 else "#C4B5FD",
                fontsize=24,
                fontweight="bold",
                ha="center",
                va="center",
            )

    prob_suffix = f" | P = {probability:.2%}" if probability is not None else ""
    status_txt = "VALID" if is_valid else "INVALID"
    ax.set_title(
        title or f"Board {bitstring} ({status_txt}{prob_suffix})",
        color=TEXT_COLOR,
        fontsize=10.5,
        fontweight="bold",
        pad=10,
    )
    fig.tight_layout()

    if save_path is not None:
        out = Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    return fig


def plot_sudoku_board_plotly(
    bitstring: str,
    *,
    probability: float | None = None,
    title: str | None = None,
) -> go.Figure:
    """Render an interactive 2x2 Mini-Sudoku board in Plotly."""
    info = check_sudoku_board(bitstring)
    g = info["grid"]
    z = [[g[1][0], g[1][1]], [g[0][0], g[0][1]]]
    text = [[f"v2 = {g[1][0]}", f"v3 = {g[1][1]}"], [f"v0 = {g[0][0]}", f"v1 = {g[0][1]}"]]

    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            text=text,
            texttemplate="%{text}",
            textfont=dict(size=18, color="#F8FAFC"),
            colorscale=[[0.0, "#312E81"], [1.0, "#0891B2"]],
            showscale=False,
            xgap=4,
            ygap=4,
            hoverinfo="text",
        )
    )
    prob_suffix = f" | P = {probability:.2%}" if probability is not None else ""
    status = "VALID" if info["is_valid"] else "INVALID"
    fig.update_layout(
        title=title or f"Board {bitstring} ({status}{prob_suffix})",
        xaxis=dict(showticklabels=False, showgrid=False, zeroline=False),
        yaxis=dict(showticklabels=False, showgrid=False, zeroline=False, scaleanchor="x"),
        plot_bgcolor=SURFACE_BG,
        paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_COLOR),
        height=270,
        margin=dict(l=20, r=20, t=45, b=20),
    )
    return fig


def render_sudoku_board_html(bitstring: str, *, probability: float | None = None) -> str:
    """Generate a glassmorphic HTML card displaying a 2x2 Mini-Sudoku board."""
    info = check_sudoku_board(bitstring)
    g = info["grid"]
    is_valid = info["is_valid"]
    badge_color = "#22D3EE" if is_valid else "#F43F5E"
    badge_text = "VALID SOLUTION" if is_valid else f"INVALID ({info['satisfied_count']}/4)"
    prob_html = (
        f'<span style="color:#A5B4FC;font-size:0.85rem;">P = {probability:.2%}</span>'
        if probability is not None
        else ""
    )

    def cell_html(label: str, val: int) -> str:
        bg = "rgba(34, 211, 238, 0.14)" if val == 1 else "rgba(139, 92, 246, 0.16)"
        fg = "#22D3EE" if val == 1 else "#C4B5FD"
        border = "rgba(34, 211, 238, 0.45)" if is_valid else "rgba(148, 163, 184, 0.25)"
        return (
            f'<div style="background:{bg};border:1px solid {border};border-radius:10px;'
            f'padding:10px;text-align:center;">'
            f'<div style="font-size:0.7rem;color:#94A3B8;">{label}</div>'
            f'<div style="font-size:1.5rem;font-weight:700;color:{fg};">{val}</div>'
            f"</div>"
        )

    return (
        f'<div style="background:rgba(17,24,43,0.85);border:1px solid {badge_color}55;'
        f'border-radius:14px;padding:14px;">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">'
        f'<span style="font-weight:700;color:#F8FAFC;font-family:monospace;font-size:1.05rem;">{bitstring}</span>'
        f'<span style="font-size:0.72rem;font-weight:600;color:{badge_color};border:1px solid {badge_color}66;'
        f'padding:2px 8px;border-radius:999px;">{badge_text}</span>'
        f"</div>"
        f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px;">'
        f'{cell_html("v0", g[0][0])}{cell_html("v1", g[0][1])}'
        f'{cell_html("v2", g[1][0])}{cell_html("v3", g[1][1])}'
        f"</div>"
        f'<div style="text-align:right;">{prob_html}</div>'
        f"</div>"
    )
