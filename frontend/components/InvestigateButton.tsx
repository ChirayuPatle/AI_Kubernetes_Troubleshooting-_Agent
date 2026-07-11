"use client";

export default function InvestigateButton() {
  const handleClick = () => {
    // Placeholder — investigation flow will be implemented later.
    console.log("Investigate Cluster clicked");
  };

  return (
    <button
      type="button"
      onClick={handleClick}
      className="mb-8 w-full rounded-lg bg-sky-500 px-6 py-3 text-sm font-semibold text-white transition hover:bg-sky-400"
    >
      Investigate Cluster
    </button>
  );
}
