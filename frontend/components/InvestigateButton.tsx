"use client";

import { useState } from "react";

import { runInvestigation } from "@/services/api";
import type { InvestigationDiagnosis, InvestigationHistoryItem } from "@/types";

interface InvestigateButtonProps {
  onProgressChange?: (steps: string[]) => void;
  onDiagnosisChange?: (diagnosis: InvestigationDiagnosis | null) => void;
  onHistoryChange?: (updater: (current: InvestigationHistoryItem[]) => InvestigationHistoryItem[]) => void;
  clusterContext?: string;
}

const progressSteps = [
  "Checking Pods",
  "Reading Logs",
  "Analyzing Events",
  "Inspecting Deployments",
  "Checking Networking",
  "AI Reasoning",
  "Root Cause Found",
];

export default function InvestigateButton({
  onProgressChange,
  onDiagnosisChange,
  onHistoryChange,
  clusterContext,
}: InvestigateButtonProps) {
  const [isLoading, setIsLoading] = useState(false);

  const handleClick = async () => {
    setIsLoading(true);
    onProgressChange?.([]);
    onDiagnosisChange?.(null);

    const steps = progressSteps.map((step) => `✓ ${step}`);
    onProgressChange?.(steps);

    try {
      const response = await runInvestigation(undefined, clusterContext || undefined);
      const diagnosis = response.diagnosis ?? null;
      onDiagnosisChange?.(diagnosis);

      if (response.status === "success") {
        const historyItem: InvestigationHistoryItem = {
          id: Date.now(),
          timestamp: new Date().toLocaleString(),
          rootCause: diagnosis?.root_cause ?? "Pending review",
          namespace: "default",
          confidence: diagnosis?.confidence ? `${diagnosis.confidence}%` : "N/A",
          status: diagnosis ? "Completed" : "Completed with warning",
        };

        onHistoryChange?.((current) => [historyItem, ...current].slice(0, 5));
      }
    } catch (error) {
      onDiagnosisChange?.({
        root_cause: "Investigation failed",
        explanation: error instanceof Error ? error.message : "Unable to reach backend.",
        suggested_fix: "Verify the FastAPI backend is running and reachable.",
        confidence: 0,
      });
    } finally {
      setIsLoading(false);
      onProgressChange?.(steps.map((step) => `${step} complete`));
    }
  };

  return (
    <button
      type="button"
      onClick={handleClick}
      disabled={isLoading}
      className="mb-8 w-full rounded-lg bg-sky-500 px-6 py-3 text-sm font-semibold text-white transition hover:bg-sky-400 disabled:cursor-not-allowed disabled:bg-slate-600"
    >
      {isLoading ? "Investigating..." : "Investigate Cluster"}
    </button>
  );
}
