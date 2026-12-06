// Cached loaders for the compressed seed data shipped in /public/data.
// Each asset is fetched + gunzipped + parsed at most once per session.
import type { History, RaceRecord } from "./elections";
import { gunzip } from "./pyodide-sim";
import { DEFAULT_WORLD, type WorldDef } from "./worlds";

const cache = new Map<string, Promise<unknown>>();

async function loadGz<T>(url: string): Promise<T> {
  let p = cache.get(url);
  if (!p) {
    p = (async () => {
      const res = await fetch(url);
      if (!res.ok) throw new Error(`Could not load ${url}`);
      const bytes = await gunzip(await res.blob());
      return JSON.parse(new TextDecoder().decode(bytes));
    })();
    cache.set(url, p);
    p.catch(() => cache.delete(url));
  }
  return p as Promise<T>;
}

export interface ElectionsData {
  [key: string]: unknown;
  year: number;
  election_history: Record<string, RaceRecord[]>;
  past_elections: PastElection[];
  city_pvi: Record<string, number>;
}
export interface PastElection {
  year: number;
  environment: string;
  environment_strength: number;
  governor_elections_held: boolean;
  senate_class: number;
  presidential_election_held: boolean;
}

export interface Property {
  id: string;
  type: string;
  category?: string | null;
  address: string;
  street?: string;
  city: string;
  state: string;
  zone?: string;
  year_built?: number;
  stories?: number;
  tier?: string;
  living_area_sqft?: number;
  floor_area_sqft?: number;
  bedrooms?: number;
  bathrooms_total?: number;
  household_size?: number;
  assessed_value?: number;
  estate_class?: string;
  employees?: number;
  features?: string[];
  description?: string;
  terrain?: { band?: string; elevation_ft?: number; distance_to_water_m?: number };
  construction?: { walls?: string; roof?: string; style?: string; build_quality?: string; solar_kw?: number; security?: string };
  plot?: { area_hectares?: number };
  location?: { lat?: number; lon?: number };
}
export interface PropertiesData {
  info: Record<string, unknown>;
  cities: Record<string, { city: string; state: string; population: number; is_state_capital?: boolean; is_federal_capital_district?: boolean; properties: Record<string, Property> }>;
}

export interface Person {
  name: string;
  demographic_group?: string;
  race?: string;
  ethnicity?: string;
  culture?: string;
  gender?: string;
  party?: string;
  quality?: number;
  birth_year?: number;
  age?: number;
  home_state?: string;
  home_city?: string;
  death_year?: number;
  retired?: boolean;
  career_status?: string;
  religion?: string;
  net_worth?: number;
  pre_politics_career?: string;
  university?: string;
  ideology?: { overall?: number; classification?: string; social?: number; economic?: number; foreign?: number };
  residence?: { property_id?: string; address?: string; city?: string; state?: string; estate_class?: string };
}

export interface Officeholder {
  office: string;
  seat: string;
  seat_id: string;
  name: string;
  party: string;
  start_year: number;
  end_year: number | null;
  home_city?: string;
  home_state?: string;
  quality?: number;
}
export interface SeatHolder {
  name: string;
  party: string;
  start_year: number;
  end_year: number | null;
  home_city?: string;
}
export interface CurrentOfficer {
  name: string;
  party: string;
  age?: number;
  home_city?: string;
  home_state?: string;
  terms?: number;
  first_elected?: number;
  next_election?: number;
  career?: string;
}
export interface PoliticalData {
  seat_history: Record<string, SeatHolder[]>;
  all_officeholders: Officeholder[];
  representatives: Record<string, CurrentOfficer>;
  governors: Record<string, CurrentOfficer>;
  senators: Record<string, CurrentOfficer>;
  president: CurrentOfficer;
  vice_president: CurrentOfficer;
  attorney_general?: CurrentOfficer | null;
}

export interface VotingReference {
  scope: "county" | "statewide fallback" | "municipality" | "named precinct proxy" | "mixed local / fallback"; geography: string; real_state: string;
  year: number; republican_share: number; source_url: string; note: string;
  years?: number[]; missing_years?: number[];
  observations?: { year: number; scope: string; geography: string; republican_share: number; source_url: string; local_weight: number }[];
}
export interface CityStats {
  city: string;
  state: string;
  population?: number;
  registered_voters?: number;
  registered_democrats?: number;
  registered_republicans?: number;
  independents?: number;
  households?: number;
  houses?: number;
  businesses?: number;
  area_ha?: number;
  avg_household_size?: number;
  is_state_capital?: boolean | undefined;
  is_federal_capital_district?: boolean | undefined;
  /** Democratic share of the two-party lean, 0-100. */
  pvi?: number | undefined;
  voting_reference?: VotingReference;
}

export const loadElections = (w: WorldDef = DEFAULT_WORLD) => loadGz<ElectionsData>(`${w.dataBase}/elections.json.gz`);
export const loadCities = (w: WorldDef = DEFAULT_WORLD) => loadGz<Record<string, CityStats>>(`${w.dataBase}/cities.json.gz`);
export const loadProperties = (w: WorldDef = DEFAULT_WORLD) => loadGz<PropertiesData>(`${w.dataBase}/properties.json.gz`);
export const loadPeople = (w: WorldDef = DEFAULT_WORLD) => loadGz<Record<string, Person>>(`${w.dataBase}/people.json.gz`);
export const loadPolitical = (w: WorldDef = DEFAULT_WORLD) => loadGz<PoliticalData>(`${w.dataBase}/political.json.gz`);

/** Full simulation state — only fetched when actually simulating or exporting. */
export async function loadSeedBytes(w: WorldDef = DEFAULT_WORLD): Promise<Uint8Array> {
  const res = await fetch(`${w.dataBase}/seed.json.gz`);
  if (!res.ok) throw new Error("Could not load the seed data");
  return gunzip(await res.blob());
}

export function slimHistory(e: ElectionsData): History {
  return { year: e.year, election_history: e.election_history };
}
