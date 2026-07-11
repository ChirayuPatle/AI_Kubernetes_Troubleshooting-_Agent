"use client";

import { useHealthCheck } from "@/hooks/useHealthCheck";

export default function SystemStatus() {
  const { data, isLoading, isError } = useHealthCheck();

  let statusText = "Ready";
  let statusColor = "text-emerald-400";

  if (isLoading) {
    statusText = "Checking...";
    statusColor = "text-amber-400";
  } else if (isError) {
    statusText = "Backend Unavailable";
    statusColor = "text-red-400";
  } else if (data?.status === "healthy") {
    statusText = "Ready";
    statusColor = "text-emerald-400";
  }

  return (
    <p className="text-sm text-slate-400">
      System Status:{" "}
      <span className={`font-medium ${statusColor}`}>{statusText}</span>
    </p>
  );
}
