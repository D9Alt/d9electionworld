import { cityStateMap, type WorldDef } from "./worlds";

export type Office = "Representative" | "Governor" | "Senator" | "President" | "Attorney General";
export const OFFICES: Office[] = ["Representative", "Governor", "Senator", "President", "Attorney General"];

export interface Candidate {
  name: string;
  party: string;
  city?: string;
  state?: string;
  age?: number;
  percent?: number;
  votes?: number;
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
  democratic_votes?: number;
  republican_votes?: number;
  total_votes?: number;
  primary_results?: Record<string, { winner: string; unopposed: boolean; total_votes: number; candidates: { name: string; votes: number }[] }>;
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
    const r = sorted[idx];
    if (!r) continue;
    const prev = idx > 0 ? sorted[idx - 1]?.winner_party ?? null : null;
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

/** Which race colors each city on the map for the chosen office. */
export function cityRaceMap(races: RaceView[], office: Office, world: WorldDef): Record<string, RaceView | undefined> {
  const cityState = cityStateMap(world);
  const map: Record<string, RaceView | undefined> = {};
  for (const city of Object.keys(world.paths)) {
    const state = cityState[city];
    if (office === "Representative") map[city] = races.find((r) => r.seat === city);
    else if (office === "President" || office === "Attorney General") map[city] = races[0];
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

export function candidateVotes(race: RaceRecord, candidate: Candidate): number | null {
  const value = candidate.votes ?? (candidate.party === "Democrat" ? race.democratic_votes : candidate.party === "Republican" ? race.republican_votes : undefined);
  return typeof value === "number" && Number.isFinite(value) ? value : null;
}

export function popularVoteTotal(race: RaceRecord): number | null {
  if (typeof race.total_votes === "number" && Number.isFinite(race.total_votes)) return race.total_votes;
  if (typeof race.democratic_votes === "number" && typeof race.republican_votes === "number") return race.democratic_votes + race.republican_votes;
  const counts = race.candidates.filter((candidate) => candidate !== null).map((candidate) => candidateVotes(race, candidate));
  return counts.length && counts.every((count) => count !== null) ? counts.reduce<number>((sum, count) => sum + (count ?? 0), 0) : null;
}

export function voteCountLabel(value: number | null): string {
  return value === null ? "Votes not recorded" : `${value.toLocaleString("en-US", { maximumFractionDigits: 0 })} votes`;
}
