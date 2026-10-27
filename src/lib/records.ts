import type { Person, PoliticalData } from "./data";
import type { History, RaceRecord, Candidate } from "./elections";

export interface Appearance {
  id: string;
  seatId: string;
  race: RaceRecord;
  candidate: Candidate;
  won: boolean;
}
export interface Tenure {
  seatId: string;
  name: string;
  party: string;
  start_year: number;
  end_year: number | null;
  [key: string]: unknown;
}
export interface PersonRecord { person: Person; elections: Appearance[]; tenures: Tenure[] }

/** Index the authoritative nested records; never merge separate candidacies or tenures. */
export function buildRecords(people: Record<string, Person>, history: History, political: Pick<PoliticalData, "seat_history">): Record<string, PersonRecord> {
  const records: Record<string, PersonRecord> = {};
  const ensure = (name: string, snapshot?: Partial<Person>) => {
    if (!records[name]) records[name] = { person: { ...snapshot, ...people[name], name }, elections: [], tenures: [] };
    return records[name];
  };
  for (const [name, person] of Object.entries(people)) ensure(name, person);
  for (const [seatId, races] of Object.entries(history.election_history ?? {})) {
    races.forEach((race, raceIndex) => race.candidates.forEach((candidate, candidateIndex) => {
      if (!candidate?.name) return;
      ensure(candidate.name, candidate).elections.push({ id: `${seatId}:${raceIndex}:${candidateIndex}`, seatId, race, candidate, won: race.winner === candidate.name });
    }));
  }
  for (const [seatId, holders] of Object.entries(political.seat_history ?? {})) {
    for (const holder of holders) {
      if (!holder.name) continue;
      ensure(holder.name, holder).tenures.push({ ...holder, seatId });
    }
  }
  for (const record of Object.values(records)) {
    record.elections.sort((a, b) => b.race.year - a.race.year);
    record.tenures.sort((a, b) => b.start_year - a.start_year);
  }
  return records;
}