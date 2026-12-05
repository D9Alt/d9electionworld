export type PredictionLabel = "Tossup" | "Tilt" | "Lean" | "Likely" | "Solid";

/** Poll-only rating among decided respondents; never reads an election result. */
export function pollPrediction(democratic: number, republican: number): { label: PredictionLabel; party: "Democrat" | "Republican" | null; margin: number } {
  const decided = democratic + republican;
  const margin = decided > 0 ? Math.abs(democratic-republican)*100/decided : 0;
  const label: PredictionLabel = margin < 1 ? "Tossup" : margin < 5 ? "Tilt" : margin < 10 ? "Lean" : margin < 15 ? "Likely" : "Solid";
  return { label, party: label === "Tossup" ? null : democratic > republican ? "Democrat" : "Republican", margin };
}

export function predictionText(d: number, r: number, previousParty: string | null): string {
  const prediction = pollPrediction(d, r);
  const flip = prediction.party && previousParty && prediction.party !== previousParty;
  return `${prediction.label}${prediction.party ? ` ${prediction.party[0]}` : ""}${flip ? " (flip)" : ""}`;
}

export function pollPredictors(d: number, r: number, undecided: number, moe: number, sourceMargins: number[]) {
  const margin = d-r;
  const sd = Math.max(.5, moe/1.96*Math.SQRT2, undecided/4);
  const chanceD = Math.min(99.9, Math.max(.1, 100/(1+Math.exp(-1.7*margin/sd))));
  return { chanceD, chanceR: 100-chanceD, margin, low: margin-moe*Math.SQRT2, high: margin+moe*Math.SQRT2,
    sourceAgreement: sourceMargins.filter((m) => Math.sign(m)===Math.sign(margin)).length,
    undecidedSwing: undecided >= Math.abs(margin) };
}