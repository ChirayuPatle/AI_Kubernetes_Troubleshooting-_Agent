import InvestigateButton from "@/components/InvestigateButton";
import SystemStatus from "@/components/SystemStatus";

export default function HomePage() {
  return (
    <main className="flex min-h-screen items-center justify-center px-6">
      <div className="w-full max-w-xl rounded-2xl border border-slate-800 bg-slate-900/60 p-10 text-center shadow-xl">
        <p className="mb-2 text-sm font-medium uppercase tracking-widest text-sky-400">
          AI Kubernetes Agent
        </p>
        <h1 className="mb-3 text-3xl font-semibold text-white">
          Troubleshoot Kubernetes with AI
        </h1>
        <p className="mb-8 text-slate-400">
          On-demand cluster investigation powered by AI reasoning.
        </p>

        <InvestigateButton />

        <SystemStatus />
      </div>
    </main>
  );
}
