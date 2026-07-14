"use client";

import { useEffect, useState } from "react";

import InvestigateButton from "@/components/InvestigateButton";
import SystemStatus from "@/components/SystemStatus";
import type { InvestigationDiagnosis, InvestigationHistoryItem, UserSession } from "@/types";

const STORAGE_KEY = "ai-k8s-session";
const HISTORY_KEY = "ai-k8s-history";

export default function HomePage() {
  const [progressSteps, setProgressSteps] = useState<string[]>([]);
  const [diagnosis, setDiagnosis] = useState<InvestigationDiagnosis | null>(null);
  const [history, setHistory] = useState<InvestigationHistoryItem[]>([]);
  const [session, setSession] = useState<UserSession | null>(null);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [clusterContext, setClusterContext] = useState("");

  useEffect(() => {
    const savedSession = window.localStorage.getItem(STORAGE_KEY);
    if (savedSession) {
      try {
        setSession(JSON.parse(savedSession));
      } catch {
        window.localStorage.removeItem(STORAGE_KEY);
      }
    }

    const savedHistory = window.localStorage.getItem(HISTORY_KEY);
    if (savedHistory) {
      try {
        setHistory(JSON.parse(savedHistory));
      } catch {
        window.localStorage.removeItem(HISTORY_KEY);
      }
    }
  }, []);

  useEffect(() => {
    if (session) {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(session));
    }
  }, [session]);

  useEffect(() => {
    window.localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
  }, [history]);

  const handleLogin = (event: React.FormEvent) => {
    event.preventDefault();
    if (!name.trim() || !email.trim()) {
      return;
    }

    setSession({ name: name.trim(), email: email.trim() });
  };

  const handleLogout = () => {
    setSession(null);
    window.localStorage.removeItem(STORAGE_KEY);
  };

  if (!session) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-950 px-6 py-10">
        <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900/80 p-8 shadow-2xl">
          <p className="mb-2 text-sm font-medium uppercase tracking-widest text-sky-400">
            AI Kubernetes Agent
          </p>
          <h1 className="mb-3 text-2xl font-semibold text-white">
            Sign in to access the dashboard
          </h1>
          <p className="mb-6 text-sm text-slate-400">
            Use this simple login to continue to the investigation experience.
          </p>

          <form onSubmit={handleLogin} className="space-y-4">
            <input
              type="text"
              value={name}
              onChange={(event) => setName(event.target.value)}
              placeholder="Your name"
              className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none"
            />
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="you@example.com"
              className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none"
            />
            <button
              type="submit"
              className="w-full rounded-lg bg-sky-500 px-4 py-3 text-sm font-semibold text-white transition hover:bg-sky-400"
            >
              Login
            </button>
          </form>
        </div>
      </main>
    );
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-950 px-6 py-10">
      <div className="w-full max-w-4xl rounded-2xl border border-slate-800 bg-slate-900/80 p-8 shadow-2xl">
        <div className="mb-8 flex flex-col gap-4 border-b border-slate-800 pb-6 md:flex-row md:items-center md:justify-between">
          <div>
            <p className="mb-2 text-sm font-medium uppercase tracking-widest text-sky-400">
              AI Kubernetes Agent
            </p>
            <h1 className="mb-3 text-3xl font-semibold text-white">
              Troubleshoot Kubernetes with AI
            </h1>
            <p className="text-slate-400">
              Welcome back, {session.name}. Run an investigation and review the diagnosis.
            </p>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 transition hover:border-slate-500 hover:text-white"
          >
            Logout
          </button>
        </div>

        <div className="mb-6 rounded-xl border border-slate-800 bg-slate-950/70 p-4">
          <label className="mb-2 block text-sm font-medium text-slate-300" htmlFor="cluster-context">
            Cluster Context
          </label>
          <input
            id="cluster-context"
            value={clusterContext}
            onChange={(event) => setClusterContext(event.target.value)}
            placeholder="e.g. docker-desktop or dev-cluster"
            className="w-full rounded-lg border border-slate-700 bg-slate-900 px-4 py-3 text-sm text-white outline-none"
          />
          <p className="mt-2 text-xs text-slate-500">
            Leave blank to use the default kubeconfig context.
          </p>
        </div>

        <InvestigateButton
          onProgressChange={setProgressSteps}
          onDiagnosisChange={setDiagnosis}
          onHistoryChange={setHistory}
          clusterContext={clusterContext}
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
