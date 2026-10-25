import { describe, it, expect } from "vitest";
import { rating, racesFor, type History } from "./elections";

describe("margin ratings match the simulator", () => {
  it("bands", () => {
    expect(rating("Republican", 2.4)).toBe("Very Close Red");
    expect(rating("Democrat", 7.4)).toBe("Lean Blue");
    expect(rating("Democrat", 14.9)).toBe("Likely Blue");
    expect(rating("Republican", 15)).toBe("Solid Red");
  });
});

describe("flips", () => {
  it("marks a seat flipped when the party changes", () => {
    const h: History = {
      year: 2030,
      election_history: {
        "Representative | Chico": [
          { year: 2026, office: "Representative", seat: "Chico", winner: "A", winner_party: "Democrat", margin: 3, candidates: [] },
          { year: 2028, office: "Representative", seat: "Chico", winner: "B", winner_party: "Republican", margin: 1, candidates: [] },
        ],
      },
    };
    expect(racesFor(h, 2028, "Representative")[0]!.flipped).toBe(true);
    expect(racesFor(h, 2026, "Representative")[0]!.flipped).toBe(false);
  });
});
