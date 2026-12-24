export type PageId =
  | "overview"
  | "studio"
  | "amplification"
  | "sudoku"
  | "oracle"
  | "diffuser"
  | "benchmarks"
  | "noise"
  | "circuits"
  | "docs";

export interface OptimalResult {
  search_space_size: number;
  num_marked: number;
  theta_radians: number;
  exact_continuous_iterations: number;
  asymptotic_estimate: number;
  recommended_iterations: number;
  expected_success_probability: number;
  initial_probability: number;
  edge_case: string;
  explanation: string;
}

export interface SearchSpace {
  num_qubits: number;
  total_states: number;
  bitstrings: string[];
  marked_states: string[];
  unmarked_states: string[];
  num_marked: number;
  target_info: Record<string, unknown>;
  oracle_mode_explanation: string;
}

export interface CircuitMetrics {
  name: string;
  num_qubits: number;
  num_clbits: number;
  depth: number;
  size: number;
  gate_count: number;
  operation_counts: Record<string, number>;
  two_qubit_gate_count: number;
  multi_qubit_gate_count: number;
  transpiled_depth?: number;
  transpiled_gate_count?: number;
  transpiled_cx_count?: number;
  transpiled_operation_counts?: Record<string, number>;
}

export interface CircuitPayload {
  name: string;
  text: string;
  image_data_url: string;
  metrics: CircuitMetrics;
  gates: { index: number; name: string; qubits: number[]; num_qubits: number }[];
  total_gate_rows: number;
}

export interface OverviewResponse {
  qiskit_version: string;
  qiskit_aer_version: string;
  default_search_space: SearchSpace;
  optimal_iterations: OptimalResult;
  latest_grover: {
    target: string;
    iterations: number;
    shots: number;
    target_probability: number;
    statevector_target_probability: number;
    target_counts: number;
    metrics: CircuitMetrics;
    probabilities: Record<string, number>;
  };
  latest_sudoku: {
    iterations: number;
    shots: number;
    combined_valid_probability: number;
    probability_0110: number;
    probability_1001: number;
    valid_boards: string[];
  };
}

export interface GroverRunResponse {
  search_space: SearchSpace;
  optimal: OptimalResult;
  iterations: number;
  shots: number;
  counts: Record<string, number>;
  probabilities: Record<string, number>;
  statevector_probabilities: Record<string, number> | null;
  target_probability: number;
  statevector_target_probability: number | null;
  individual_target_probabilities: Record<string, number>;
  most_frequent_state: string;
  most_frequent_probability: number;
  metadata: Record<string, unknown>;
  circuit: CircuitPayload;
}

export interface AmplificationStep {
  iterations: number;
  measured_probability: number;
  statevector_probability: number;
  theoretical_probability: number;
  rotation_angle_deg: number;
  probabilities: Record<string, number>;
  counts: Record<string, number>;
  phase: "initial" | "amplifying" | "optimal" | "overshooting";
  target_counts?: number;
  circuit_depth?: number;
}

export interface AmplificationResponse {
  num_qubits: number;
  search_space_size: number;
  targets: string[];
  optimal: OptimalResult;
  theta_deg: number;
  summary: Record<string, unknown>[];
  iteration_details: AmplificationStep[];
  amplitude_stages: {
    initial: Record<string, number>;
    after_oracle: Record<string, number>;
    after_diffuser: Record<string, number>;
    mean_after_oracle: number;
  };
  explanations: {
    amplification: string;
    overshooting: string;
  };
}

export interface SudokuResponse {
  iterations: number;
  shots: number;
  optimal_iterations: number;
  valid_boards: string[];
  combined_valid_probability: number;
  statevector_valid_probability: number;
  theoretical_valid_probability: number;
  probability_0110: number;
  probability_1001: number;
  counts_0110: number;
  counts_1001: number;
  board_table: {
    board: string;
    counts: number;
    probability: number;
    is_valid_classical: boolean;
  }[];
  classical_evaluations: {
    bitstring: string;
    grid: number[][];
    satisfied_count: number;
    is_valid: boolean;
  }[];
  clauses: { index: number; a: string; b: string; label: string }[];
  oracle_verification: {
    ancillas_uncomputed: boolean;
    ancilla_zero_probability: number;
    quantum_marked_boards: string[];
    classical_valid_boards: string[];
  };
  comparison: Record<string, number>[];
  circuit: CircuitPayload;
}

export interface OracleInspectResponse {
  mode: "target" | "sudoku";
  targets: string[];
  amplitudes: Record<string, number>;
  probabilities: Record<string, number>;
  is_valid: boolean;
  marked_phases_inverted?: boolean;
  unmarked_phases_unchanged?: boolean;
  ancillas_uncomputed?: boolean;
  ancilla_zero_probability?: number;
  probabilities_remain_uniform: boolean;
  explanation: string;
  circuit: CircuitPayload;
}

export interface DiffuserInspectResponse {
  num_qubits: number;
  sample_target: string;
  unitary_matches_exact: boolean;
  inversion_about_mean_matches: boolean;
  is_valid: boolean;
  mean_amplitude_before_diffusion: number;
  target_amplitude_before: number;
  target_amplitude_after: number;
  target_probability_after: number;
  amplitudes_before: Record<string, number>;
  amplitudes_after: Record<string, number>;
  explanation: string;
  circuit: CircuitPayload;
}

export interface BenchmarkRow {
  num_qubits: number;
  search_space_size: number;
  num_marked: number;
  target: string;
  classical_avg_queries: number;
  classical_worst_queries: number;
  classical_sample_queries: number;
  classical_time_ms: number;
  grover_iterations: number;
  quantum_oracle_queries: number;
  measurement_shots: number;
  target_probability: number;
  statevector_probability: number;
  circuit_depth: number;
  gate_count: number;
  transpiled_depth: number;
  transpiled_cx_count: number;
  quantum_simulation_time_ms: number;
  query_speedup_vs_avg: number;
  query_speedup_vs_worst: number;
}

export interface BenchmarkResponse {
  rows: BenchmarkRow[];
  theoretical_scaling: Record<string, number>[];
  explanation: string;
}

export interface NoiseCircuitSummary {
  ideal_probabilities: Record<string, number>;
  noisy_probabilities: Record<string, number>;
  ideal_target_probability: number;
  noisy_target_probability: number;
  probability_degradation: number;
  tvd: number;
  top_ideal_states: [string, number][];
  top_noisy_states: [string, number][];
  transpiled_depth: number;
  transpiled_cx_count: number;
  noise_applied: boolean;
}

export interface NoiseResponse {
  comparison: Record<string, unknown>[];
  sweep: {
    two_qubit_error: number;
    grover_valid_prob: number;
    sudoku_valid_prob: number;
    grover_cx_count: number;
    sudoku_cx_count: number;
  }[];
  grover: NoiseCircuitSummary;
  sudoku: NoiseCircuitSummary;
  explanation: string;
}
