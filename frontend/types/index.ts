export interface HealthResponse {
  status: string;
  service: string;
}

export interface InvestigationDiagnosis {
  root_cause?: string | null;
  explanation?: string | null;
  suggested_fix?: string | null;
  fix?: string | null;
  kubectl_command?: string | null;
  confidence?: number | null;
  confidence_reasoning?: string | null;
}

export interface InvestigationResponse {
  status: string;
  investigation?: {
    pods?: Record<string, unknown>;
    logs?: Record<string, unknown>;
    events?: Record<string, unknown>;
    deployments?: Record<string, unknown>;
    network?: Record<string, unknown>;
  } | null;
  diagnosis?: InvestigationDiagnosis | null;
  message?: string | null;
}

export interface InvestigationHistoryItem {
  id: number;
  timestamp: string;
  rootCause: string;
  namespace: string;
  confidence: string;
  status: string;
}

export interface UserSession {
  name: string;
  email: string;
}
