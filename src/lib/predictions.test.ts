import { describe, expect, it } from "vitest";
import { pollPrediction, predictionText, pollPredictors } from "./predictions";

describe("poll-only predictions", () => {
  it("marks projected seat flips and not tossups or same-party leads", () => {
    expect(predictionText(60, 40, "Republican")).toBe("Solid D (flip)");
    expect(predictionText(40, 60, "Democrat")).toBe("Solid R (flip)");
    expect(predictionText(60, 40, "Democrat")).toBe("Solid D");
    expect(predictionText(50, 50, "Republican")).toBe("Tossup");
    expect(pollPredictors(40, 45, 15, 4, [-4,-5,-6]).undecidedSwing).toBe(true);
  });
  it("classifies tossup, tilt, lean, likely and solid among decided voters", () => {
    expect(pollPrediction(40, 40).label).toBe("Tossup");
    expect(pollPrediction(51, 49).label).toBe("Tilt");
    expect(pollPrediction(53, 47).label).toBe("Lean");
    expect(pollPrediction(56, 44).label).toBe("Likely");
    expect(pollPrediction(60, 40).label).toBe("Solid");
  });
  it("does not turn undecided voters into guaranteed party support", () => {
    expect(pollPrediction(30, 30)).toEqual({ label: "Tossup", party: null, margin: 0 });
    expect(pollPrediction(0, 0).label).toBe("Tossup");
    expect(pollPrediction(32, 48).party).toBe("Republican");
  });
});