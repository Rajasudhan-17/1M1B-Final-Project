"""Central configuration constants for Quantum Search Lab."""

from __future__ import annotations

from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent
RESULTS_DIR = PROJECT_ROOT / "results"
EXPERIMENTS_DIR = RESULTS_DIR / "experiments"
CHARTS_DIR = RESULTS_DIR / "charts"
DOCS_DIR = PROJECT_ROOT / "docs"

# Interactive search-space bounds
MIN_QUBITS = 2
MAX_QUBITS = 8
DEFAULT_QUBITS = 4
DEFAULT_TARGET = "1011"
DEFAULT_SHOTS = 1024
DEFAULT_SEED = 42

# Mini-Sudoku (2x2 binary) configuration
SUDOKU_NUM_VARS = 4
SUDOKU_VALID_STATES: tuple[str, ...] = ("0110", "1001")
SUDOKU_DEFAULT_ITERATIONS = 2

# Noise experiment defaults
DEFAULT_TWO_QUBIT_DEPOLARIZING_ERROR = 0.02
