import axios from "axios";

import type { InvestigationResponse } from "@/types";

const apiBaseUrl =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const apiClient = axios.create({
  baseURL: apiBaseUrl,
  headers: {
    "Content-Type": "application/json",
  },
});

export async function fetchHealth() {
  const response = await apiClient.get<{ status: string; service: string }>(
    "/health",
  );
  return response.data;
}

export async function runInvestigation(namespace?: string | null, clusterContext?: string | null) {
  const response = await apiClient.post<InvestigationResponse>("/investigate", {
    namespace: namespace ?? undefined,
    cluster_context: clusterContext ?? undefined,
  });
  return response.data;
}
