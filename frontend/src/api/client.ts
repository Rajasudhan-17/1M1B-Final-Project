import type {
  AmplificationResponse,
  BenchmarkResponse,
  CircuitPayload,
  DiffuserInspectResponse,
  GroverRunResponse,
  NoiseResponse,
  OracleInspectResponse,
  OverviewResponse,
  SudokuResponse,
} from "../types/quantum";

async function apiRequest<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options?.headers ?? {}) },
    ...options,
  });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const errData = await res.json();
      if (errData?.detail) message = String(errData.detail);
    } catch {
      // ignore non-json error body
    }
    throw new Error(message);
  }
  return (await res.json()) as T;
}

export const api = {
  getOverview: () => apiRequest<OverviewResponse>("/api/overview"),

  runGrover: (payload: {
    num_qubits: number;
    targets: string[];
    iterations: number;
    shots: number;
    seed?: number | null;
  }) =>
    apiRequest<GroverRunResponse>("/api/grover/run", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  runAmplification: (payload: {
    num_qubits: number;
    targets: string[];
    max_iterations: number;
    shots: number;
    seed?: number | null;
  }) =>
    apiRequest<AmplificationResponse>("/api/amplification/run", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  solveSudoku: (payload: { iterations: number; shots: number; seed?: number | null }) =>
    apiRequest<SudokuResponse>("/api/sudoku/solve", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  inspectOracle: (payload: { mode: "target" | "sudoku"; targets: string[] }) =>
    apiRequest<OracleInspectResponse>("/api/oracle/inspect", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  inspectDiffuser: (payload: { num_qubits: number; sample_target: string }) =>
    apiRequest<DiffuserInspectResponse>("/api/diffuser/inspect", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  runBenchmarks: (payload: { max_qubits: number; shots: number; seed?: number | null }) =>
    apiRequest<BenchmarkResponse>("/api/benchmarks/run", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  runNoise: (payload: {
    two_qubit_error: number;
    single_qubit_error: number;
    readout_error: number;
    shots: number;
    seed?: number | null;
  }) =>
    apiRequest<NoiseResponse>("/api/noise/run", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  inspectCircuit: (payload: {
    circuit_type: "grover" | "oracle" | "diffuser" | "sudoku_oracle" | "sudoku_solver";
    num_qubits: number;
    target: string;
    iterations: number;
    decompose: boolean;
  }) =>
    apiRequest<CircuitPayload>("/api/circuits/inspect", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};
