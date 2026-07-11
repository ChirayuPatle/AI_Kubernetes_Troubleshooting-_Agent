export interface HealthResponse {
  status: string;
  service: string;
}

export interface DiagnosisResponse {
  root_cause: string | null;
  suggested_fix: string | null;
}
