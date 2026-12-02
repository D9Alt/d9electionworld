import { describe, expect, it } from "vitest";
import { pollPrediction } from "./predictions";

describe("poll-only predictions", () => {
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