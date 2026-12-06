import { CITY_PATHS as MI_PATHS, STATES as MI_STATES } from "./michigan-geo";
import { CITY_PATHS as GA_PATHS, STATES as GA_STATES } from "./georgia-geo";
import { CITY_PATHS as SC2_PATHS, STATES as SC2_STATES } from "./southern-california-geo";
import { CITY_PATHS as VT_PATHS, STATES as VT_STATES } from "./vermont-geo";
// Registry of playable worlds. Each world runs its own original Python simulator
// unchanged in the browser and keeps its own compressed seed assets + save file.
import { CITY_PATHS as NORCAL_PATHS, STATES as NORCAL_STATES } from "./norcal-geo";
import { CITY_PATHS as INDIANA_PATHS, STATES as INDIANA_STATES } from "./indiana-geo";
import { CITY_PATHS as TEXAS_PATHS, STATES as TEXAS_STATES } from "./texas-geo";
import { CITY_PATHS as PA_PATHS, STATES as PA_STATES } from "./pennsylvania-geo";
import { CITY_PATHS as LA_PATHS, STATES as LA_STATES } from "./louisiana-geo";
import { CITY_PATHS as AK_PATHS, STATES as AK_STATES } from "./alaska-geo";
import { CITY_PATHS as FL_PATHS, STATES as FL_STATES } from "./florida-geo";
import { CITY_PATHS as AZ_PATHS, STATES as AZ_STATES } from "./arizona-geo";
import { CITY_PATHS as CC_PATHS, STATES as CC_STATES } from "./central-california-geo";
import { CITY_PATHS as CO_PATHS, STATES as CO_STATES } from "./colorado-geo";
import { CITY_PATHS as ND_PATHS, STATES as ND_STATES } from "./north-dakota-geo";
import { CITY_PATHS as KS_PATHS, STATES as KS_STATES } from "./kansas-geo";
import { CITY_PATHS as SC_PATHS, STATES as SC_STATES } from "./south-carolina-geo";
import { CITY_PATHS as TN_PATHS, STATES as TN_STATES } from "./tennessee-geo";
import { CITY_PATHS as WV_PATHS, STATES as WV_STATES } from "./west-virginia-geo";
import { STATES as WY_STATES } from "./wyoming-geo";
import { CITY_PATHS as WY_PATHS } from "./wyoming-display-geo";
import { CITY_PATHS as ME_PATHS, STATES as ME_STATES } from "./maine-geo";
import { CITY_PATHS as NJ_PATHS, STATES as NJ_STATES } from "./new-jersey-geo";

export interface WorldDef {
  id: string;
  name: string;
  shortName: string;
  beta?: boolean;
  /** Simulator + property builder served from /public/sim. */
  simFile: string;
  builderFile?: string;
  /** Module names used inside the Pyodide filesystem. */
  moduleName: string;
  builderModule?: string;
  /** Direction of the world's partisan index. */
  pviParty?: "Republican" | "Democrat";
  /** Extra files the simulator expects next to it (e.g. the city SVG). */
  extraFiles?: { url: string; name: string }[];
  /** History filename the simulator reads/writes. */
  historyName: string;
  /** Base path for the compressed browsing assets. */
  dataBase: string;
  viewBox: string;
  paths: Record<string, { d: string; cx: number; cy: number }>;
  states: Record<string, string[]>;
  /** Next election year of the built-in seed. */
  firstYear: number;
}

export const WORLDS: [WorldDef, ...WorldDef[]] = [
  {
    id: "norcal",
    name: "Republic of Northern California",
    shortName: "NorCal",
    simFile: "/sim/NorCal_Simulator_Full.py",
    builderFile: "/sim/norcal_property_builder.py",
    moduleName: "norcal_sim",
    builderModule: "norcal_property_builder",
    historyName: "NorCal.json",
    dataBase: "/data",
    viewBox: "0 0 61 64",
    paths: NORCAL_PATHS,
    states: NORCAL_STATES,
    firstYear: 2226,
  },
  {
    id: "indiana",
    name: "Republic of Indiana",
    shortName: "Indiana",
    simFile: "/sim/Indiana_Simulator.py",
    builderFile: "/sim/indiana_property_builder.py",
    moduleName: "indiana_sim",
    builderModule: "indiana_property_builder",
    extraFiles: [{ url: "/sim/Indiana_Cities.svg", name: "Indiana_Cities.svg" }],
    historyName: "Indiana.json",
    dataBase: "/data/indiana",
    viewBox: "0 0 48 88",
    paths: INDIANA_PATHS,
    states: INDIANA_STATES,
    firstYear: 2028,
  },
  {
    id: "texas",
    name: "Republic of Texas",
    shortName: "Texas",
    simFile: "/sim/Texas_Simulator_Full.py",
    moduleName: "texas_sim",
    historyName: "Texas.json",
    dataBase: "/data/texas",
    viewBox: "0 0 109 112",
    paths: TEXAS_PATHS,
    states: TEXAS_STATES,
    pviParty: "Republican",
    firstYear: 2026,
  },
  {
    id: "pennsylvania",
    name: "Republic of Pennsylvania",
    shortName: "Pennsylvania",
    simFile: "/sim/Pennsylvania_Simulator.py",
    moduleName: "pennsylvania_sim",
    historyName: "Pennsylvania.json",
    dataBase: "/data/pennsylvania",
    viewBox: "0 0 88 48",
    paths: PA_PATHS,
    states: PA_STATES,
    pviParty: "Republican",
    firstYear: 2026,
  },
  {
    id: "louisiana",
    name: "Republic of Louisiana",
    shortName: "Louisiana",
    simFile: "/sim/Louisiana_Simulator.py",
    moduleName: "louisiana_sim",
    historyName: "Louisiana.json",
    dataBase: "/data/louisiana",
    viewBox: "0 0 63 64",
    paths: LA_PATHS,
    states: LA_STATES,
    pviParty: "Republican",
    firstYear: 2026,
  },
  {
    id: "alaska",
    name: "Republic of Alaska",
    shortName: "Alaska",
    simFile: "/sim/Alaska_Simulator.py",
    moduleName: "alaska_sim",
    historyName: "Alaska.json",
    dataBase: "/data/alaska",
    viewBox: "0 0 112 108",
    paths: AK_PATHS,
    states: AK_STATES,
    pviParty: "Republican",
    firstYear: 2026,
  },
  {
    id: "florida",
    name: "Republic of Florida",
    shortName: "Florida",
    simFile: "/sim/Florida_Simulator.py",
    moduleName: "florida_sim",
    historyName: "Florida.json",
    dataBase: "/data/florida",
    viewBox: "0 0 118 128",
    paths: FL_PATHS,
    states: FL_STATES,
    pviParty: "Republican",
    firstYear: 2026,
  },
  {
    id: "arizona", name: "Republic of Arizona", shortName: "Arizona",
    simFile: "/sim/Arizona_Simulator.py", moduleName: "arizona_sim",
    historyName: "Arizona.json", dataBase: "/data/arizona", viewBox: "0 0 64 64",
    paths: AZ_PATHS, states: AZ_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "central-california", name: "Republic of Central California", shortName: "Central California",
    simFile: "/sim/CentralCalifornia_Simulator.py", moduleName: "central_california_sim",
    historyName: "CentralCalifornia.json", dataBase: "/data/central-california", viewBox: "0 0 64 64",
    paths: CC_PATHS, states: CC_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "colorado", name: "Republic of Colorado", shortName: "Colorado",
    simFile: "/sim/Colorado_Simulator.py", moduleName: "colorado_sim",
    historyName: "Colorado.json", dataBase: "/data/colorado", viewBox: "0 0 80 56",
    paths: CO_PATHS, states: CO_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "north-dakota", name: "Republic of North Dakota", shortName: "North Dakota",
    simFile: "/sim/NorthDakota_Simulator.py", moduleName: "north_dakota_sim",
    historyName: "NorthDakota.json", dataBase: "/data/north-dakota", viewBox: "0 0 87 56",
    paths: ND_PATHS, states: ND_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "kansas", name: "Republic of Kansas", shortName: "Kansas",
    simFile: "/sim/Kansas_Simulator.py", moduleName: "kansas_sim",
    historyName: "Kansas.json", dataBase: "/data/kansas", viewBox: "0 0 88 48",
    paths: KS_PATHS, states: KS_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "south-carolina", name: "Republic of South Carolina", shortName: "South Carolina",
    simFile: "/sim/SouthCarolina_Simulator.py", moduleName: "south_carolina_sim",
    historyName: "SouthCarolina.json", dataBase: "/data/south-carolina", viewBox: "0 0 64 64",
    paths: SC_PATHS, states: SC_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "tennessee", name: "Republic of Tennessee", shortName: "Tennessee",
    simFile: "/sim/Tennessee_Simulator.py", moduleName: "tennessee_sim",
    historyName: "Tennessee.json", dataBase: "/data/tennessee", viewBox: "0 0 128 32",
    paths: TN_PATHS, states: TN_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "west-virginia", name: "Republic of West Virginia", shortName: "West Virginia",
    simFile: "/sim/WestVirginia_Simulator.py", moduleName: "west_virginia_sim",
    historyName: "WestVirginia.json", dataBase: "/data/west-virginia", viewBox: "0 0 72 64",
    paths: WV_PATHS, states: WV_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "wyoming", name: "Republic of Wyoming", shortName: "Wyoming",
    simFile: "/sim/Wyoming_Simulator.py", moduleName: "wyoming_sim",
    historyName: "Wyoming.json", dataBase: "/data/wyoming", viewBox: "0 0 80 64",
    paths: WY_PATHS, states: WY_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "maine", name: "Republic of Maine", shortName: "Maine",
    simFile: "/sim/Maine_Simulator.py", moduleName: "maine_sim",
    historyName: "Maine.json", dataBase: "/data/maine", viewBox: "0 0 56 80",
    paths: ME_PATHS, states: ME_STATES, pviParty: "Republican", firstYear: 2026,
  },
  {
    id: "new-jersey", name: "Republic of New Jersey", shortName: "New Jersey",
    simFile: "/sim/NewJersey_Simulator.py", moduleName: "new_jersey_sim",
    historyName: "NewJersey.json", dataBase: "/data/new-jersey", viewBox: "0 0 47 87",
    paths: NJ_PATHS, states: NJ_STATES, pviParty: "Republican", firstYear: 2026,
  },
  { id: "vermont", name: "Republic of Vermont", shortName: "Vermont", simFile: "/sim/Vermont_Simulator.py", moduleName: "vermont_sim", historyName: "Vermont.json", dataBase: "/data/vermont", viewBox: "0 0 56 80", paths: VT_PATHS, states: VT_STATES, pviParty: "Republican", firstYear: 2026 },
  { id: "michigan", name: "Republic of Michigan", shortName: "Michigan", simFile: "/sim/Michigan_Simulator.py", moduleName: "michigan_sim", historyName: "Michigan.json", dataBase: "/data/michigan", viewBox: "0 0 60 63", paths: MI_PATHS, states: MI_STATES, pviParty: "Republican", firstYear: 2026 },
  { id: "georgia", name: "Republic of Georgia", shortName: "Georgia", simFile: "/sim/Georgia_Simulator.py", moduleName: "georgia_sim", historyName: "Georgia.json", dataBase: "/data/georgia", viewBox: "0 0 53 72", paths: GA_PATHS, states: GA_STATES, pviParty: "Republican", firstYear: 2026 },
  { id: "southern-california", name: "Republic of Southern California", shortName: "Southern California", simFile: "/sim/SouthernCalifornia_Simulator.py", moduleName: "southern_california_sim", historyName: "SouthernCalifornia.json", dataBase: "/data/southern-california", viewBox: "0 0 64 64", paths: SC2_PATHS, states: SC2_STATES, pviParty: "Republican", firstYear: 2026 },
];

export const DEFAULT_WORLD = WORLDS[0];

export function worldById(id: string | null | undefined): WorldDef {
  return WORLDS.find((w) => w.id === id) ?? DEFAULT_WORLD;
}

/** city -> state lookup for a world. */
export function cityStateMap(def: WorldDef): Record<string, string> {
  return Object.fromEntries(Object.entries(def.states).flatMap(([s, cs]) => cs.map((c) => [c, s])));
}
