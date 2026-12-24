"""FastAPI REST API exposing the real Qiskit 2.x Quantum Search Lab backend."""

from __future__ import annotations

import base64
import io
import math
from pathlib import Path
from typing import Any, Literal

import matplotlib.pyplot as plt
import qiskit
import qiskit_aer
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from benchmarks.benchmark_service import run_benchmark_suite
from benchmarks.complexity_analysis import COMPLEXITY_EXPLANATION, analyze_scaling
from config import DEFAULT_QUBITS, DEFAULT_SEED, DEFAULT_SHOTS, DEFAULT_TARGET, PROJECT_ROOT, RESULTS_DIR
from experiments.amplification_experiment import AMPLITUDE_AMPLIFICATION_EXPLANATION, run_amplification_sweep
from experiments.noise_experiment import NOISE_DEGRADATION_EXPLANATION, run_noise_comparison_experiment
from experiments.overshooting_experiment import OVERSHOOTING_EXPLANATION
from experiments.sudoku_experiment import compare_sudoku_iterations, solve_mini_sudoku
from quantum.circuit_metrics import extract_circuit_metrics
from quantum.diffuser import INVERSION_ABOUT_MEAN_EXPLANATION, create_diffuser, verify_diffuser
from quantum.grover_engine import build_grover_circuit, run_grover
from quantum.iteration_optimizer import calculate_optimal_iterations, theoretical_probability_curve
from quantum.phase_oracle import (
    PHASE_KICKBACK_EXPLANATION,
    create_multi_target_oracle,
    create_target_oracle,
    verify_phase_oracle,
)
from quantum.search_space import (
    KNOWN_VS_UNKNOWN_TARGET_NOTE,
    create_superposition_circuit,
    generate_search_space,
    verify_uniform_superposition,
)
from quantum.sudoku_oracle import (
    SUDOKU_CLAUSES,
    check_sudoku_board,
    create_sudoku_oracle,
    find_valid_sudoku_boards_classically,
    verify_sudoku_oracle,
)
from simulators.ideal_simulator import run_statevector_simulation
from visualization.circuit_viewer import render_circuit_figure, render_circuit_text


def _circuit_to_payload(qc, *, decompose: bool = False) -> dict[str, Any]:
    """Render a Qiskit circuit into text, base64 dark PNG, metrics, and gate list."""
    target_qc = qc.decompose() if decompose else qc
    text_diagram = render_circuit_text(target_qc, decompose=False, fold=96)
    fig = render_circuit_figure(target_qc, decompose=False, fold=24, dark_mode=True)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=170, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    png_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    metrics = extract_circuit_metrics(qc, include_transpiled=True)
    gates = [
        {
            "index": idx,
            "name": inst.operation.name,
            "qubits": [qc.find_bit(q).index for q in inst.qubits],
            "num_qubits": len(inst.qubits),
        }
        for idx, inst in enumerate(target_qc.data)
        if inst.operation.name != "barrier"
    ]
    return {
        "name": qc.name,
        "text": text_diagram,
        "image_data_url": f"data:image/png;base64,{png_b64}",
        "metrics": metrics,
        "gates": gates[:120],
        "total_gate_rows": len(gates),
    }


app = FastAPI(
    title="Quantum Search Lab API",
    version="1.0.0",
    description="Real Qiskit 2.x & Qiskit Aer backend for Grover's Search Algorithm & Mini-Sudoku.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchSpaceRequest(BaseModel):
    num_qubits: int = Field(default=DEFAULT_QUBITS, ge=2, le=8)
    targets: list[str] = Field(default_factory=lambda: [DEFAULT_TARGET])


class GroverRunRequest(BaseModel):
    num_qubits: int = Field(default=DEFAULT_QUBITS, ge=2, le=8)
    targets: list[str] = Field(default_factory=lambda: [DEFAULT_TARGET])
    iterations: int = Field(default=3, ge=0, le=20)
    shots: int = Field(default=DEFAULT_SHOTS, ge=64, le=8192)
    seed: int | None = DEFAULT_SEED


class AmplificationRequest(BaseModel):
    num_qubits: int = Field(default=4, ge=2, le=6)
    targets: list[str] = Field(default_factory=lambda: ["1011"])
    max_iterations: int = Field(default=5, ge=1, le=12)
    shots: int = Field(default=DEFAULT_SHOTS, ge=64, le=8192)
    seed: int | None = DEFAULT_SEED


class SudokuRequest(BaseModel):
    iterations: int = Field(default=2, ge=0, le=6)
    shots: int = Field(default=DEFAULT_SHOTS, ge=64, le=8192)
    seed: int | None = DEFAULT_SEED


class OracleInspectRequest(BaseModel):
    mode: Literal["target", "sudoku"] = "target"
    targets: list[str] = Field(default_factory=lambda: ["1011"])


class DiffuserInspectRequest(BaseModel):
    num_qubits: int = Field(default=4, ge=2, le=6)
    sample_target: str = "1011"


class BenchmarkRequest(BaseModel):
    max_qubits: int = Field(default=6, ge=3, le=6)
    shots: int = Field(default=DEFAULT_SHOTS, ge=64, le=4096)
    seed: int | None = DEFAULT_SEED


class NoiseRequest(BaseModel):
    two_qubit_error: float = Field(default=0.02, ge=0.0, le=0.25)
    single_qubit_error: float = Field(default=0.001, ge=0.0, le=0.1)
    readout_error: float = Field(default=0.0, ge=0.0, le=0.2)
    shots: int = Field(default=DEFAULT_SHOTS, ge=64, le=4096)
    seed: int | None = DEFAULT_SEED


class CircuitInspectRequest(BaseModel):
    circuit_type: Literal["grover", "oracle", "diffuser", "sudoku_oracle", "sudoku_solver"] = "grover"
    num_qubits: int = Field(default=4, ge=2, le=6)
    target: str = "1011"
    iterations: int = Field(default=2, ge=1, le=6)
    decompose: bool = False


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "qiskit_version": qiskit.__version__,
        "qiskit_aer_version": qiskit_aer.__version__,
    }


@app.get("/api/overview")
def overview() -> dict[str, Any]:
    space = generate_search_space(4, "1011")
    opt = calculate_optimal_iterations(space.total_states, space.num_marked)
    grover_res = run_grover(
        create_target_oracle("1011"),
        create_diffuser(4),
        4,
        iterations=opt.recommended_iterations,
        shots=1024,
        target_states="1011",
        seed=42,
    )
    sudoku_res = solve_mini_sudoku(shots=1024, iterations=2, seed=42)
    return {
        "qiskit_version": qiskit.__version__,
        "qiskit_aer_version": qiskit_aer.__version__,
        "default_search_space": space.to_dict(),
        "optimal_iterations": opt.to_dict(),
        "latest_grover": {
            "target": "1011",
            "iterations": grover_res.iterations,
            "shots": grover_res.shots,
            "target_probability": grover_res.target_probability,
            "statevector_target_probability": grover_res.statevector_target_probability,
            "target_counts": grover_res.counts["1011"],
            "metrics": grover_res.metrics,
            "probabilities": grover_res.probabilities,
        },
        "latest_sudoku": {
            "iterations": sudoku_res["iterations"],
            "shots": sudoku_res["shots"],
            "combined_valid_probability": sudoku_res["combined_valid_probability"],
            "probability_0110": sudoku_res["probability_0110"],
            "probability_1001": sudoku_res["probability_1001"],
            "valid_boards": list(sudoku_res["valid_boards"]),
        },
    }


@app.post("/api/search-space")
def api_search_space(req: SearchSpaceRequest) -> dict[str, Any]:
    try:
        space = generate_search_space(req.num_qubits, req.targets)
        opt = calculate_optimal_iterations(space.total_states, space.num_marked)
        uniform = verify_uniform_superposition(req.num_qubits)
        return {
            "search_space": space.to_dict(),
            "optimal": opt.to_dict(),
            "uniform_probabilities": uniform["probabilities"],
            "expected_uniform_probability": uniform["expected_probability"],
        }
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/grover/run")
def api_grover_run(req: GroverRunRequest) -> dict[str, Any]:
    try:
        space = generate_search_space(req.num_qubits, req.targets)
        opt = calculate_optimal_iterations(space.total_states, space.num_marked)
        oracle = create_multi_target_oracle(space.marked_states, n=req.num_qubits)
        diffuser = create_diffuser(req.num_qubits)
        res = run_grover(
            oracle,
            diffuser,
            req.num_qubits,
            iterations=req.iterations,
            shots=req.shots,
            target_states=space.marked_states,
            seed=req.seed,
        )
        circuit_payload = _circuit_to_payload(res.circuit, decompose=False)
        return {
            "search_space": space.to_dict(),
            "optimal": opt.to_dict(),
            "iterations": res.iterations,
            "shots": res.shots,
            "counts": res.counts,
            "probabilities": res.probabilities,
            "statevector_probabilities": res.statevector_probabilities,
            "target_probability": res.target_probability,
            "statevector_target_probability": res.statevector_target_probability,
            "individual_target_probabilities": res.individual_target_probabilities,
            "most_frequent_state": res.most_frequent_state,
            "most_frequent_probability": res.most_frequent_probability,
            "metadata": res.metadata,
            "circuit": circuit_payload,
        }
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/amplification/run")
def api_amplification_run(req: AmplificationRequest) -> dict[str, Any]:
    try:
        sweep = run_amplification_sweep(
            n=req.num_qubits,
            targets=req.targets,
            iterations=tuple(range(1, req.max_iterations + 1)),
            shots=req.shots,
            seed=req.seed,
            include_initial_baseline=True,
            save_outputs=False,
        )
        N = sweep["search_space_size"]
        M = len(sweep["targets"])
        theta = math.asin(math.sqrt(M / N))
        baseline = sweep["baseline"]

        iteration_details: list[dict[str, Any]] = []
        if baseline is not None:
            iteration_details.append(
                {
                    "iterations": 0,
                    "measured_probability": baseline.target_probability,
                    "statevector_probability": baseline.statevector_target_probability,
                    "theoretical_probability": M / N,
                    "rotation_angle_deg": math.degrees(theta),
                    "probabilities": baseline.probabilities,
                    "counts": baseline.counts,
                    "phase": "initial",
                }
            )
        for row in sweep["summary_df"].to_dict(orient="records"):
            r = int(row["iterations"])
            run_obj = sweep["runs"][r]
            iteration_details.append(
                {
                    **row,
                    "rotation_angle_deg": math.degrees((2 * r + 1) * theta),
                    "probabilities": run_obj.probabilities,
                    "counts": run_obj.counts,
                }
            )

        # Also compute exact 1-step amplitude trajectory (before oracle -> after oracle -> after diffuser)
        pre_qc = create_superposition_circuit(req.num_qubits)
        oracle_qc = create_multi_target_oracle(sweep["targets"], n=req.num_qubits)
        diff_qc = create_diffuser(req.num_qubits)

        after_oracle_qc = pre_qc.copy()
        after_oracle_qc.compose(oracle_qc, inplace=True)
        after_diff_qc = after_oracle_qc.copy()
        after_diff_qc.compose(diff_qc, inplace=True)

        from qiskit.quantum_info import Statevector

        states = [format(i, f"0{req.num_qubits}b") for i in range(N)]
        amps_init = dict(zip(states, [float(x.real) for x in Statevector.from_instruction(pre_qc).data]))
        amps_oracle = dict(zip(states, [float(x.real) for x in Statevector.from_instruction(after_oracle_qc).data]))
        amps_diff = dict(zip(states, [float(x.real) for x in Statevector.from_instruction(after_diff_qc).data]))

        return {
            "num_qubits": req.num_qubits,
            "search_space_size": N,
            "targets": list(sweep["targets"]),
            "optimal": sweep["optimal"].to_dict(),
            "theta_deg": math.degrees(theta),
            "summary": sweep["summary_df"].to_dict(orient="records"),
            "iteration_details": iteration_details,
            "amplitude_stages": {
                "initial": amps_init,
                "after_oracle": amps_oracle,
                "after_diffuser": amps_diff,
                "mean_after_oracle": float(sum(amps_oracle.values()) / N),
            },
            "explanations": {
                "amplification": AMPLITUDE_AMPLIFICATION_EXPLANATION,
                "overshooting": OVERSHOOTING_EXPLANATION,
            },
        }
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/sudoku/solve")
def api_sudoku_solve(req: SudokuRequest) -> dict[str, Any]:
    try:
        comp = compare_sudoku_iterations(
            shots=req.shots,
            iteration_counts=sorted({1, 2, req.iterations}),
            seed=req.seed,
            save_outputs=False,
        )
        selected = comp["runs"][req.iterations]
        oracle_ver = verify_sudoku_oracle()
        exec_res = selected["execution"]
        circuit_payload = _circuit_to_payload(exec_res.circuit, decompose=False)

        return {
            "iterations": req.iterations,
            "shots": req.shots,
            "optimal_iterations": selected["optimal_iterations"],
            "valid_boards": list(selected["valid_boards"]),
            "combined_valid_probability": selected["combined_valid_probability"],
            "statevector_valid_probability": selected["statevector_valid_probability"],
            "theoretical_valid_probability": selected["theoretical_valid_probability"],
            "probability_0110": selected["probability_0110"],
            "probability_1001": selected["probability_1001"],
            "counts_0110": selected["counts_0110"],
            "counts_1001": selected["counts_1001"],
            "board_table": selected["board_table"],
            "classical_evaluations": selected["classical_verification"]["evaluations"],
            "clauses": [
                {"index": i, "a": f"v{a}", "b": f"v{b}", "label": lbl}
                for i, (a, b, lbl) in enumerate(SUDOKU_CLAUSES)
            ],
            "oracle_verification": {
                "ancillas_uncomputed": oracle_ver["ancillas_uncomputed"],
                "ancilla_zero_probability": oracle_ver["ancilla_zero_probability"],
                "quantum_marked_boards": list(oracle_ver["quantum_marked_boards"]),
                "classical_valid_boards": list(oracle_ver["classical_valid_boards"]),
            },
            "comparison": comp["comparison_df"].to_dict(orient="records"),
            "circuit": circuit_payload,
        }
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/oracle/inspect")
def api_oracle_inspect(req: OracleInspectRequest) -> dict[str, Any]:
    try:
        if req.mode == "sudoku":
            oracle = create_sudoku_oracle(prepare_output_ancilla=True)
            ver = verify_sudoku_oracle()
            circuit_payload = _circuit_to_payload(oracle, decompose=False)
            return {
                "mode": "sudoku",
                "targets": list(ver["quantum_marked_boards"]),
                "amplitudes": ver["amplitudes"],
                "probabilities": {k: float(v**2) for k, v in ver["amplitudes"].items()},
                "is_valid": ver["is_valid"],
                "ancillas_uncomputed": ver["ancillas_uncomputed"],
                "ancilla_zero_probability": ver["ancilla_zero_probability"],
                "probabilities_remain_uniform": True,
                "explanation": PHASE_KICKBACK_EXPLANATION,
                "circuit": circuit_payload,
            }

        if not req.targets:
            raise ValueError("Provide at least one target bitstring.")
        n = len(req.targets[0].strip())
        oracle = create_multi_target_oracle(req.targets, n=n)
        ver = verify_phase_oracle(oracle, req.targets, num_search_qubits=n)
        circuit_payload = _circuit_to_payload(oracle, decompose=False)
        return {
            "mode": "target",
            "targets": ver["expected_targets"],
            "amplitudes": ver["amplitudes"],
            "probabilities": ver["probabilities"],
            "is_valid": ver["is_valid"],
            "marked_phases_inverted": ver["marked_phases_inverted"],
            "unmarked_phases_unchanged": ver["unmarked_phases_unchanged"],
            "probabilities_remain_uniform": ver["probabilities_remain_uniform"],
            "explanation": ver["explanation"],
            "circuit": circuit_payload,
        }
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/diffuser/inspect")
def api_diffuser_inspect(req: DiffuserInspectRequest) -> dict[str, Any]:
    try:
        ver = verify_diffuser(req.num_qubits, sample_target=req.sample_target)
        circuit_payload = _circuit_to_payload(ver["circuit"], decompose=False)
        return {
            "num_qubits": ver["num_qubits"],
            "sample_target": ver["sample_target"],
            "unitary_matches_exact": ver["unitary_matches_exact"],
            "inversion_about_mean_matches": ver["inversion_about_mean_matches"],
            "is_valid": ver["is_valid"],
            "mean_amplitude_before_diffusion": ver["mean_amplitude_before_diffusion"],
            "target_amplitude_before": ver["target_amplitude_before"],
            "target_amplitude_after": ver["target_amplitude_after"],
            "target_probability_after": ver["target_probability_after"],
            "amplitudes_before": ver["amplitudes_before"],
            "amplitudes_after": ver["amplitudes_after"],
            "explanation": ver["explanation"],
            "circuit": circuit_payload,
        }
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/benchmarks/run")
def api_benchmarks_run(req: BenchmarkRequest) -> dict[str, Any]:
    try:
        suite = run_benchmark_suite(
            qubit_counts=tuple(range(2, req.max_qubits + 1)),
            shots=req.shots,
            seed=req.seed,
            save_outputs=True,
        )
        scaling = analyze_scaling(tuple(range(2, min(10, req.max_qubits + 4))), num_marked=1)
        return {
            "rows": suite["benchmark_df"].to_dict(orient="records"),
            "theoretical_scaling": scaling.to_dict(orient="records"),
            "explanation": COMPLEXITY_EXPLANATION,
        }
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/benchmarks/download")
def api_benchmarks_download() -> FileResponse:
    csv_path = RESULTS_DIR / "benchmark_results.csv"
    if not csv_path.exists():
        run_benchmark_suite(qubit_counts=(2, 3, 4, 5, 6), shots=1024, seed=42, save_outputs=True)
    return FileResponse(path=csv_path, filename="benchmark_results.csv", media_type="text/csv")


@app.post("/api/noise/run")
def api_noise_run(req: NoiseRequest) -> dict[str, Any]:
    try:
        exp = run_noise_comparison_experiment(
            two_qubit_error=req.two_qubit_error,
            single_qubit_error=req.single_qubit_error,
            readout_error=req.readout_error,
            shots=req.shots,
            seed=req.seed,
            save_outputs=False,
        )
        return {
            "comparison": exp["comparison_df"].to_dict(orient="records"),
            "sweep": exp["sweep_df"].to_dict(orient="records"),
            "grover": {
                "ideal_probabilities": exp["grover_comparison"]["ideal_probabilities"],
                "noisy_probabilities": exp["grover_comparison"]["noisy_probabilities"],
                "ideal_target_probability": exp["grover_comparison"]["ideal_target_probability"],
                "noisy_target_probability": exp["grover_comparison"]["noisy_target_probability"],
                "probability_degradation": exp["grover_comparison"]["probability_degradation"],
                "tvd": exp["grover_comparison"]["total_variation_distance"],
                "top_ideal_states": exp["grover_comparison"]["top_ideal_states"],
                "top_noisy_states": exp["grover_comparison"]["top_noisy_states"],
                "transpiled_depth": exp["grover_comparison"]["transpiled_depth"],
                "transpiled_cx_count": exp["grover_comparison"]["transpiled_cx_count"],
                "noise_applied": exp["grover_comparison"]["noise_applied_to_circuit"],
            },
            "sudoku": {
                "ideal_probabilities": exp["sudoku_comparison"]["ideal_probabilities"],
                "noisy_probabilities": exp["sudoku_comparison"]["noisy_probabilities"],
                "ideal_target_probability": exp["sudoku_comparison"]["ideal_target_probability"],
                "noisy_target_probability": exp["sudoku_comparison"]["noisy_target_probability"],
                "probability_degradation": exp["sudoku_comparison"]["probability_degradation"],
                "tvd": exp["sudoku_comparison"]["total_variation_distance"],
                "top_ideal_states": exp["sudoku_comparison"]["top_ideal_states"],
                "top_noisy_states": exp["sudoku_comparison"]["top_noisy_states"],
                "transpiled_depth": exp["sudoku_comparison"]["transpiled_depth"],
                "transpiled_cx_count": exp["sudoku_comparison"]["transpiled_cx_count"],
                "noise_applied": exp["sudoku_comparison"]["noise_applied_to_circuit"],
            },
            "explanation": NOISE_DEGRADATION_EXPLANATION,
        }
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/circuits/inspect")
def api_circuits_inspect(req: CircuitInspectRequest) -> dict[str, Any]:
    try:
        if req.circuit_type == "oracle":
            qc = create_target_oracle(req.target)
        elif req.circuit_type == "diffuser":
            qc = create_diffuser(req.num_qubits)
        elif req.circuit_type == "grover":
            oracle = create_target_oracle(req.target)
            diff = create_diffuser(len(req.target))
            qc = build_grover_circuit(oracle, diff, len(req.target), req.iterations, measure=True)
        elif req.circuit_type == "sudoku_oracle":
            qc = create_sudoku_oracle(prepare_output_ancilla=True)
        else:
            qc = build_grover_circuit(
                create_sudoku_oracle(prepare_output_ancilla=True),
                create_diffuser(4),
                4,
                req.iterations,
                measure=True,
            )
        return _circuit_to_payload(qc, decompose=req.decompose)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# Serve built React SPA when present
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"
if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        target_file = FRONTEND_DIST / full_path
        if full_path and target_file.exists() and target_file.is_file():
            return FileResponse(target_file)
        return FileResponse(FRONTEND_DIST / "index.html")
