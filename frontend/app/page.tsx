"use client";

import { useState } from "react";

import InvestigateButton from "@/components/InvestigateButton";
import SystemStatus from "@/components/SystemStatus";
import type { InvestigationDiagnosis, InvestigationHistoryItem } from "@/types";

export default function HomePage() {
  const [progressSteps, setProgressSteps] = useState<string[]>([]);
  const [diagnosis, setDiagnosis] = useState<InvestigationDiagnosis | null>(null);
  const [history, setHistory] = useState<InvestigationHistoryItem[]>([]);

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-950 px-6 py-10">
      <div className="w-full max-w-4xl rounded-2xl border border-slate-800 bg-slate-900/80 p-8 shadow-2xl">
        <div className="mb-8 text-center">
          <p className="mb-2 text-sm font-medium uppercase tracking-widest text-sky-400">
            AI Kubernetes Agent
          </p>
          <h1 className="mb-3 text-3xl font-semibold text-white">
            Troubleshoot Kubernetes with AI
          </h1>
          <p className="text-slate-400">
            Run a quick investigation and receive a beginner-friendly diagnosis.
          </p>
        </div>

        <InvestigateButton
          onProgressChange={setProgressSteps}
          onDiagnosisChange={setDiagnosis}
          onHistoryChange={setHistory}
        />

        <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
          <section className="rounded-xl border border-slate-800 bg-slate-950/70 p-6">
            <h2 className="mb-4 text-lg font-semibold text-white">
              Investigation Status
            </h2>
            <ul className="space-y-2 text-sm text-slate-300">
              {progressSteps.length === 0 ? (
                <li className="text-slate-500">No investigation started yet.</li>
              ) : (
                progressSteps.map((step) => <li key={step}>{step}</li>)
              )}
            </ul>
          </section>

          <section className="rounded-xl border border-slate-800 bg-slate-950/70 p-6">
            <h2 className="mb-4 text-lg font-semibold text-white">Diagnosis</h2>
            {diagnosis ? (
              <div className="space-y-3 text-sm text-slate-300">
                <div>
                  <p className="text-slate-500">Root Cause</p>
                  <p className="font-medium text-white">{diagnosis.root_cause}</p>
                </div>
                <div>
                  <p className="text-slate-500">Explanation</p>
                  <p>{diagnosis.explanation}</p>
                </div>
                <div>
                  <p className="text-slate-500">Suggested Fix</p>
                  <p>{diagnosis.suggested_fix ?? diagnosis.fix}</p>
                </div>
                <div>
                  <p className="text-slate-500">kubectl Command</p>
                  <p className="font-mono text-xs text-sky-300">
                    {diagnosis.kubectl_command ?? "Not available"}
                  </p>
                </div>
                <div>
                  <p className="text-slate-500">Confidence</p>
                  <p>{diagnosis.confidence ?? 0}%</p>
                </div>
              </div>
            ) : (
              <p className="text-sm text-slate-500">
                Run an investigation to see the AI diagnosis here.
              </p>
            )}
          </section>
        </div>

        <section className="mt-6 rounded-xl border border-slate-800 bg-slate-950/70 p-6">
          <h2 className="mb-4 text-lg font-semibold text-white">
            Recent Investigations
          </h2>
          {history.length === 0 ? (
            <p className="text-sm text-slate-500">No history yet.</p>
          ) : (
            <div className="overflow-hidden rounded-lg border border-slate-800">
              <table className="min-w-full divide-y divide-slate-800 text-sm text-slate-300">
                <thead className="bg-slate-900/80 text-left text-slate-400">
                  <tr>
                    <th className="px-4 py-3">Timestamp</th>
                    <th className="px-4 py-3">Root Cause</th>
                    <th className="px-4 py-3">Namespace</th>
                    <th className="px-4 py-3">Confidence</th>
                    <th className="px-4 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {history.map((item) => (
                    <tr key={item.id}>
                      <td className="px-4 py-3">{item.timestamp}</td>
                      <td className="px-4 py-3">{item.rootCause}</td>
                      <td className="px-4 py-3">{item.namespace}</td>
                      <td className="px-4 py-3">{item.confidence}</td>
                      <td className="px-4 py-3">{item.status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <div className="mt-8">
          <SystemStatus />
        </div>
      </div>
    </main>
  );
}
