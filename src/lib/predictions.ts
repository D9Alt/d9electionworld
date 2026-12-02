export type PredictionLabel = "Tossup" | "Tilt" | "Lean" | "Likely" | "Solid";

/** Poll-only rating among decided respondents; never reads an election result. */
export function pollPrediction(democratic: number, republican: number): { label: PredictionLabel; party: "Democrat" | "Republican" | null; margin: number } {
  const decided = democratic + republican;
  const margin = decided > 0 ? Math.abs(democratic-republican)*100/decided : 0;
  const label: PredictionLabel = margin < 1 ? "Tossup" : margin < 5 ? "Tilt" : margin < 10 ? "Lean" : margin < 15 ? "Likely" : "Solid";
  return { label, party: label === "Tossup" ? null : democratic > republican ? "Democrat" : "Republican", margin };
}