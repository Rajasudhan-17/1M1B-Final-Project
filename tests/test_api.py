"""Phase 9/10 API integration tests: FastAPI endpoints + React SPA serving."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.server import app

client = TestClient(app)


def test_health_and_overview_endpoints() -> None:
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    overview = client.get("/api/overview")
    assert overview.status_code == 200
    data = overview.json()
    assert data["default_search_space"]["total_states"] == 16
    assert data["latest_grover"]["target_probability"] > 0.90
    assert data["latest_sudoku"]["combined_valid_probability"] > 0.88


def test_studio_amplification_and_sudoku_endpoints() -> None:
    grover = client.post(
        "/api/grover/run",
        json={"num_qubits": 4, "targets": ["1011"], "iterations": 3, "shots": 512, "seed": 42},
    )
    assert grover.status_code == 200
    g_data = grover.json()
    assert g_data["target_probability"] > 0.90
    assert g_data["circuit"]["image_data_url"].startswith("data:image/png;base64,")

    amp = client.post(
        "/api/amplification/run",
        json={"num_qubits": 4, "targets": ["1011"], "max_iterations": 5, "shots": 512, "seed": 42},
    )
    assert amp.status_code == 200
    a_data = amp.json()
    assert len(a_data["iteration_details"]) == 6  # r=0..5
    assert a_data["optimal"]["recommended_iterations"] == 3

    sudoku = client.post(
        "/api/sudoku/solve",
        json={"iterations": 2, "shots": 512, "seed": 42},
    )
    assert sudoku.status_code == 200
    s_data = sudoku.json()
    assert s_data["combined_valid_probability"] > 0.88
    assert s_data["oracle_verification"]["ancillas_uncomputed"] is True


def test_oracle_diffuser_benchmarks_noise_and_circuits_endpoints() -> None:
    oracle = client.post("/api/oracle/inspect", json={"mode": "target", "targets": ["1011"]})
    assert oracle.status_code == 200
    assert oracle.json()["is_valid"] is True

    sudoku_oracle = client.post("/api/oracle/inspect", json={"mode": "sudoku", "targets": ["1011"]})
    assert sudoku_oracle.status_code == 200
    assert sudoku_oracle.json()["ancillas_uncomputed"] is True

    diffuser = client.post("/api/diffuser/inspect", json={"num_qubits": 4, "sample_target": "1011"})
    assert diffuser.status_code == 200
    assert diffuser.json()["unitary_matches_exact"] is True

    bench = client.post("/api/benchmarks/run", json={"max_qubits": 4, "shots": 256, "seed": 42})
    assert bench.status_code == 200
    assert len(bench.json()["rows"]) == 3

    csv_resp = client.get("/api/benchmarks/download")
    assert csv_resp.status_code == 200
    assert "classical_avg_queries" in csv_resp.text

    noise = client.post(
        "/api/noise/run",
        json={"two_qubit_error": 0.02, "single_qubit_error": 0.001, "readout_error": 0.0, "shots": 256, "seed": 42},
    )
    assert noise.status_code == 200
    n_data = noise.json()
    assert n_data["grover"]["noise_applied"] is True
    assert n_data["grover"]["noisy_target_probability"] < n_data["grover"]["ideal_target_probability"]

    circuit = client.post(
        "/api/circuits/inspect",
        json={"circuit_type": "sudoku_solver", "num_qubits": 4, "target": "1011", "iterations": 2, "decompose": False},
    )
    assert circuit.status_code == 200
    assert circuit.json()["metrics"]["num_qubits"] == 9


def test_invalid_inputs_return_400_and_spa_serves_html() -> None:
    bad = client.post(
        "/api/grover/run",
        json={"num_qubits": 4, "targets": ["1021"], "iterations": 3, "shots": 512},
    )
    assert bad.status_code == 400

    spa = client.get("/")
    assert spa.status_code == 200
    assert "QUANTUM SEARCH LAB" in spa.text
