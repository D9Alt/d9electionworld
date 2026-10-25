import { CITY_PATHS, STATES } from "./norcal-geo";

export type Office = "Representative" | "Governor" | "Senator" | "President";
export const OFFICES: Office[] = ["Representative", "Governor", "Senator", "President"];

export interface Candidate {
  name: string;
  party: string;
  city?: string;
  state?: string;
  age?: number;
  percent?: number;
}
export interface RaceRecord {
  year: number;
  office: Office;
  seat: string;
  incumbent_status?: string;
  election_type?: string;
  winner: string | null;
  winner_party: string | null;
  margin: number;
  candidates: (Candidate | null)[];
}
export interface History {
  year: number;
  election_history?: Record<string, RaceRecord[]>;
  [k: string]: unknown;
}

export interface RaceView extends RaceRecord {
  seatId: string;
  previousParty: string | null;
  flipped: boolean;
  rating: string;
}

// Margin bands copied from get_svg_map_classification in the simulator.
export function rating(party: string | null, margin: number): string {
  const m = Math.abs(margin || 0);
  const side = party === "Republican" ? "Red" : party === "Democrat" ? "Blue" : null;
  if (!side) return "Tie";
  if (m < 2.5) return `Very Close ${side}`;
  if (m < 7.5) return `Lean ${side}`;
  if (m < 15) return `Likely ${side}`;
  return `Solid ${side}`;
}

export const RATING_VAR: Record<string, string> = {
  "Very Close Red": "var(--rep-1)",
  "Lean Red": "var(--rep-2)",
  "Likely Red": "var(--rep-3)",
  "Solid Red": "var(--rep-4)",
  "Very Close Blue": "var(--dem-1)",
  "Lean Blue": "var(--dem-2)",
  "Likely Blue": "var(--dem-3)",
  "Solid Blue": "var(--dem-4)",
  Tie: "var(--neutral-map)",
};

export function electionYears(h: History | null): number[] {
  const ys = new Set<number>();
  for (const races of Object.values(h?.election_history ?? {})) for (const r of races) ys.add(r.year);
  return [...ys].sort((a, b) => a - b);
}

export function racesFor(h: History | null, year: number, office: Office): RaceView[] {
  const out: RaceView[] = [];
  for (const [seatId, races] of Object.entries(h?.election_history ?? {})) {
    if (!seatId.startsWith(office + " |")) continue;
    const sorted = [...races].sort((a, b) => a.year - b.year);
    const idx = sorted.findIndex((r) => r.year === year);
    if (idx < 0) continue;
    const r = sorted[idx]!;
    const prev = idx > 0 ? sorted[idx - 1]!.winner_party : null;
    out.push({
      ...r,
      seatId,
      previousParty: prev,
      flipped: !!prev && !!r.winner_party && prev !== r.winner_party,
      rating: rating(r.winner_party, r.margin),
    });
  }
  return out;
}

export const CITY_STATE: Record<string, string> = Object.fromEntries(
  Object.entries(STATES).flatMap(([s, cs]) => cs.map((c) => [c, s])),
);

/** Which race colors each mainland city on the map for the chosen office. */
export function cityRaceMap(races: RaceView[], office: Office): Record<string, RaceView | undefined> {
  const map: Record<string, RaceView | undefined> = {};
  for (const city of Object.keys(CITY_PATHS)) {
    const state = CITY_STATE[city];
    if (office === "Representative") map[city] = races.find((r) => r.seat === city);
    else if (office === "President") map[city] = races[0];
    else map[city] = races.filter((r) => r.seat === state || r.seat.startsWith(state + " |")).sort((a, b) => a.seat.localeCompare(b.seat))[0];
  }
  return map;
}

export function summarize(races: RaceView[]) {
  let dem = 0, rep = 0, flipsD = 0, flipsR = 0;
  for (const r of races) {
    if (r.winner_party === "Democrat") { dem++; if (r.flipped) flipsD++; }
    if (r.winner_party === "Republican") { rep++; if (r.flipped) flipsR++; }
  }
  return { dem, rep, flipsD, flipsR };
}

export function isValidHistory(x: unknown): x is History {
  return !!x && typeof x === "object" && typeof (x as History).year === "number";
}
