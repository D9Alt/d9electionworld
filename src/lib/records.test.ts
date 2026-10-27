import { describe, expect, it } from "vitest";
import { buildRecords } from "./records";
import type { History } from "./elections";

describe("complete political records", () => {
  const history: History = { year: 2228, election_history: {
    "Representative | Chico": [2026, 2224, 2226].map((year) => ({ year, office: "Representative", seat: "Chico", winner: "A", winner_party: "Democrat", margin: 3, candidates: [{ name: "A", party: "Democrat", percent: 51.5 }, { name: "B", party: "Republican", percent: 48.5 }] })),
  } };
  it("includes every winning and losing appearance as new elections are run", () => {
    const records = buildRecords({ A: { name: "A" }, B: { name: "B" } }, history, { seat_history: {} });
    expect(records['B']?.elections.map((e) => e.race.year)).toEqual([2226, 2224, 2026]);
    expect(records['B']?.elections.every((e) => !e.won)).toBe(true);
    expect(records['A']?.elections.filter((e) => e.won)).toHaveLength(3);
  });
  it("keeps registry-only politicians", () => {
    expect(buildRecords({ C: { name: "C" } }, history, { seat_history: {} })['C']?.elections).toEqual([]);
  });
  it("preserves every separate tenure including an open current tenure", () => {
    const records = buildRecords({}, history, { seat_history: { "Representative | Chico": [
      { name: "A", party: "Democrat", start_year: 2026, end_year: 2030 },
      { name: "A", party: "Democrat", start_year: 2224, end_year: null },
    ] } });
    expect(records['A']?.tenures.map((t) => [t.start_year, t.end_year])).toEqual([[2224, null], [2026, 2030]]);
  });
});