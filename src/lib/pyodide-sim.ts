// Runs the user's original Python simulators + property builders unchanged, in the browser via Pyodide.
import type { WorldDef } from "./worlds";
import { rating, type History, type RaceView } from "./elections";

const PYODIDE_VERSION = "0.26.4";
const BASE = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const DIR = "/home/pyodide";

type Py = {
  runPython: (code: string) => unknown;
  FS: {
    writeFile: (p: string, d: string | Uint8Array) => void;
    readFile: (p: string) => Uint8Array;
  };
};

// One Pyodide instance per world — each simulator keeps its own module state.
const instances = new Map<string, Promise<Py>>();

function loadScript(src: string) {
  return new Promise<void>((res, rej) => {
    const s = document.createElement("script");
    s.src = src;
    s.onload = () => res();
    s.onerror = () => rej(new Error("Could not load the simulator engine"));
    document.head.appendChild(s);
  });
}

export function loadSimulator(world: WorldDef): Promise<Py> {
  let ready = instances.get(world.id);
  if (ready) return ready;
  ready = (async () => {
    await loadScript(BASE + "pyodide.js");
    const py = (await (window as unknown as { loadPyodide: (o: object) => Promise<Py> }).loadPyodide({ indexURL: BASE })) as Py;
    const extras = world.extraFiles ?? [];
    const [sim, builder, sandbox, cultural, controls, registration, polling, votingReference, demographicModule, demographicData, primaryModule, quirkModule, quirkData, ...extraFiles] = await Promise.all([
      fetch(world.simFile).then((r) => r.text()),
      world.builderFile ? fetch(world.builderFile).then((r) => r.text()) : Promise.resolve(null),
      fetch("/sim/sandbox.py").then((r) => r.text()),
      fetch("/sim/cultural_names.py").then((r) => r.text()),
      fetch("/sim/election_controls.py").then((r) => r.text()),
      fetch("/sim/registration.py").then((r) => r.text()),
      fetch("/sim/polling.py").then((r) => r.text()),
      fetch("/sim/voting_reference.py").then((r) => r.text()),
      fetch("/sim/demographics.py").then((r) => r.text()),
      fetch("/data/demographic-references.json").then((r) => r.text()),
      fetch("/sim/primaries.py").then((r) => r.text()),
      fetch("/sim/world_quirks.py").then((r) => r.text()),
      fetch("/sim/world_quirks.json").then((r) => r.text()),
      ...extras.map((f) => fetch(f.url).then((r) => r.text())),
    ]);
    py.FS.writeFile(`${DIR}/${world.moduleName}.py`, sim);
    py.FS.writeFile(`${DIR}/sandbox.py`, sandbox);
    py.FS.writeFile(`${DIR}/cultural_names.py`, cultural);
    py.FS.writeFile(`${DIR}/election_controls.py`, controls);
    py.FS.writeFile(`${DIR}/registration.py`, registration);
    py.FS.writeFile(`${DIR}/polling.py`, polling);
    py.FS.writeFile(`${DIR}/voting_reference.py`, votingReference);
    py.FS.writeFile(`${DIR}/demographics.py`, demographicModule);
    py.FS.writeFile(`${DIR}/demographic_data.json`, demographicData);
    py.FS.writeFile(`${DIR}/primaries.py`, primaryModule);
    py.FS.writeFile(`${DIR}/world_quirks.py`, quirkModule);
    py.FS.writeFile(`${DIR}/world_quirks.json`, quirkData);
    if (builder && world.builderModule) py.FS.writeFile(`${DIR}/${world.builderModule}.py`, builder);
    extras.forEach((f, i) => {
      const content = extraFiles[i];
      if (content !== undefined) py.FS.writeFile(`${DIR}/${f.name}`, content);
    });
    const history = `${DIR}/${world.historyName}`;
    py.runPython(`
import sys, io, os, contextlib, importlib, random, copy, hashlib
sys.path.insert(0, "${DIR}")
import ${world.moduleName}
import sandbox, cultural_names, election_controls, registration, primaries, world_quirks, json
cultural_names.install(${world.moduleName}, "${world.id}")
registration.install(${world.moduleName}, "${world.id}")
world_quirks.install(${world.moduleName}, "${world.id}")
_prepared_rows = None
_prepared_rng = None
_prepared_hash = None
def _configure(path, preview=False):
    importlib.reload(${world.moduleName})
    ${world.moduleName}._culture_installed = False
    cultural_names.install(${world.moduleName}, "${world.id}")
    registration.install(${world.moduleName}, "${world.id}")
    ${world.moduleName}._quirks_installed = False
    world_quirks.install(${world.moduleName}, "${world.id}")
    ${world.moduleName}.PROPERTY_OPTIONS["skip"] = preview
    ${world.moduleName}.HISTORY_FILE = path
def _prepare_cycle(environment, environment_name):
    global _prepared_rows, _prepared_rng, _prepared_hash
    _prepared_rng = random.getstate()
    _prepared_hash = hashlib.sha256(open("${history}", "rb").read()).hexdigest()
    _preview_path = "${DIR}/upcoming_preview.json"
    with open(_preview_path, "wb") as f:
        f.write(open("${history}", "rb").read())
    _configure(_preview_path, True)
    rows = []
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            election_controls.run(${world.moduleName}, lambda: ${world.moduleName}.main("ideology-and-elections"), environment, environment_name, "${world.id}", capture=rows)
        primaries.create_pools(${world.moduleName}, rows)
        primaries.eligible_people(${world.moduleName}, rows, json.load(open("${history}")))
        _prepared_rows = rows
        return json.dumps(election_controls.forecast(${world.moduleName}, "${world.id}", rows, environment, {}))
    finally:
        random.setstate(_prepared_rng)
        os.remove(_preview_path)
def _run_cycle(has_history, environment=None, environment_name=None, scandals=None, use_prepared=False):
    if not has_history and os.path.exists("${history}"):
        os.remove("${history}")
    if use_prepared:
        if _prepared_rows is None or hashlib.sha256(open("${history}", "rb").read()).hexdigest() != _prepared_hash:
            raise ValueError("Saved world changed; prepare the election again")
        random.setstate(_prepared_rng)
    _configure("${history}")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        election_controls.run(${world.moduleName}, lambda: ${world.moduleName}.main("ideology-and-elections"), environment, environment_name, "${world.id}", _prepared_rows if use_prepared else None, scandals)
    return buf.getvalue()
`);
    return py;
  })();
  instances.set(world.id, ready);
  ready.catch(() => instances.delete(world.id));
  return ready;
}

export interface SandboxCandidate {
  name: string; party: string; quality: number; culture: string; home_city: string;
  isIncumbent?: boolean;
  fundraising?: number;
  demographic_group?: string; race?: string; ethnicity?: string;
}
export interface SandboxSeat {
  seatId: string; office: RaceView["office"]; seat: string; cities: string[];
  candidates: SandboxCandidate[]; previousParty: string | null; incumbentIndex: number | null;
}

/** Compact personal political state only; never substitute seed records for a loaded world. */
function sandboxSource(history: History | null, year: number) {
  const source = { year } as Record<string, unknown>;
  for (const key of ["politicians", "representatives", "governors", "senators", "president", "vice_president", "attorney_general", "election_history", "seat_history"]) {
    if (history?.[key] !== undefined) source[key] = history[key];
  }
  return source;
}

export async function createSandbox(world: WorldDef, history: History | null, seed: number): Promise<SandboxSeat[]> {
  const py = await loadSimulator(world);
  py.FS.writeFile(`${DIR}/sandbox_source.json`, JSON.stringify(sandboxSource(history, history?.year ?? world.firstYear)));
  return JSON.parse(py.runPython(`
_sandbox_source = json.load(open("${DIR}/sandbox_source.json"))
json.dumps(sandbox.create_roster(${world.moduleName}, "${world.id}", _sandbox_source, ${seed}))
`) as string);
}

export async function evaluateSandbox(world: WorldDef, seats: SandboxSeat[], environment: number, seed: number): Promise<RaceView[]> {
  const py = await loadSimulator(world);
  py.FS.writeFile(`${DIR}/sandbox_roster.json`, JSON.stringify(seats));
  const races: RaceView[] = JSON.parse(py.runPython(`json.dumps(sandbox.evaluate(${world.moduleName}, _sandbox_source, json.load(open("${DIR}/sandbox_roster.json")), ${environment}, ${seed}, "${world.id}"))`) as string);
  return races.map((race) => ({ ...race, rating: rating(race.winner_party, race.margin) }));
}

export async function generateSandboxName(world: WorldDef, culture: string, city: string, seed: number): Promise<string> {
  const py = await loadSimulator(world);
  py.FS.writeFile(`${DIR}/sandbox_name.json`, JSON.stringify({ culture, city, seed }));
  return py.runPython(`
_name_options = json.load(open("${DIR}/sandbox_name.json"))
sandbox.rename(${world.moduleName}, _sandbox_source, _name_options["culture"], _name_options["city"], _name_options["seed"])
`) as string;
}

/** Runs one election cycle (elections + property update). Input/output are the raw history bytes exactly as the simulator writes them. */
export interface NextEnvironment { name: string; strength: number }
export interface CandidateScandal { severity: number; description: string; fundraising?: number; primary_candidates?: SandboxCandidate[] }
export type ScandalSettings = Record<string, Record<string, CandidateScandal>>;
export interface SimulatedPoll { democratic_percent: number; republican_percent: number; undecided_percent: number; margin_of_error: number; sample_size: number; confidence_level: number }
export interface PrimaryView {
  candidates: SandboxCandidate[]; pool: SandboxCandidate[]; unopposed: boolean;
  eligible: SandboxCandidate[];
  result: { winner: string | null; total_votes: number; candidates: (SandboxCandidate & { votes: number })[] } | null;
  poll_sources: { source: string; simulated: boolean; candidates: { name: string; percent: number }[]; undecided_percent: number; sample_size: number; margin_of_error: number }[];
}
export interface UpcomingMatchup {
  seatId: string; seat: string; office: RaceView["office"]; candidates: SandboxCandidate[];
  poll: SimulatedPoll;
  poll_sources: (SimulatedPoll & { source: string; simulated: boolean })[];
  primaries: Record<string, PrimaryView>;
  primary_done: boolean;
  previous_party: string | null;
}

export async function reassignPolitician(world: WorldDef, environment: NextEnvironment, campaigns: ScandalSettings, seatId: string, party: string, name: string): Promise<{ campaigns: ScandalSettings; rows: UpcomingMatchup[] }> {
  const py = await loadSimulator(world);
  py.FS.writeFile(`${DIR}/reassign.json`, JSON.stringify({ environment, campaigns, seatId, party, name }));
  return JSON.parse(py.runPython(`_reassign = json.load(open("${DIR}/reassign.json"))
_campaigns = primaries.reassign(${world.moduleName}, _prepared_rows, _reassign["campaigns"], _reassign["seatId"], _reassign["party"], _reassign["name"])
json.dumps({"campaigns": _campaigns, "rows": election_controls.forecast(${world.moduleName}, "${world.id}", _prepared_rows, _reassign["environment"]["strength"], _campaigns)})`) as string);
}

export async function runPrimaries(world: WorldDef, environment: NextEnvironment, campaigns: ScandalSettings): Promise<UpcomingMatchup[]> {
  const py = await loadSimulator(world);
  py.FS.writeFile(`${DIR}/primary_options.json`, JSON.stringify({ environment, campaigns }));
  return JSON.parse(py.runPython(`_primary_options = json.load(open("${DIR}/primary_options.json"))
primaries.resolve(${world.moduleName}, _prepared_rows, _primary_options["campaigns"])
json.dumps(election_controls.forecast(${world.moduleName}, "${world.id}", _prepared_rows, _primary_options["environment"]["strength"], _primary_options["campaigns"]))`) as string);
}

export async function prepareElection(world: WorldDef, history: Uint8Array, environment: NextEnvironment): Promise<UpcomingMatchup[]> {
  const py = await loadSimulator(world);
  py.FS.writeFile(`${DIR}/${world.historyName}`, history);
  py.FS.writeFile(`${DIR}/prepare_options.json`, JSON.stringify(environment));
  return JSON.parse(py.runPython(`_options = json.load(open("${DIR}/prepare_options.json"))
_prepare_cycle(_options["strength"], _options["name"])`) as string);
}

export async function forecastElection(world: WorldDef, environment: NextEnvironment, scandals: ScandalSettings): Promise<UpcomingMatchup[]> {
  const py = await loadSimulator(world);
  py.FS.writeFile(`${DIR}/forecast_options.json`, JSON.stringify({ environment, scandals }));
  return JSON.parse(py.runPython(`_forecast = json.load(open("${DIR}/forecast_options.json"))
json.dumps(election_controls.forecast(${world.moduleName}, "${world.id}", _prepared_rows, _forecast["environment"]["strength"], _forecast["scandals"]))`) as string);
}

export async function previewEnvironment(world: WorldDef): Promise<NextEnvironment> {
  const py = await loadSimulator(world);
  return JSON.parse(py.runPython(`json.dumps(election_controls.preview_environment(${world.moduleName}))`) as string);
}

export async function runCycle(world: WorldDef, history: Uint8Array | null, environment?: NextEnvironment, scandals?: ScandalSettings): Promise<{ history: Uint8Array; log: string }> {
  const py = await loadSimulator(world);
  const path = `${DIR}/${world.historyName}`;
  if (history) py.FS.writeFile(path, history);
  py.FS.writeFile(`${DIR}/next_environment.json`, JSON.stringify(environment ?? null));
  py.FS.writeFile(`${DIR}/scandals.json`, JSON.stringify(scandals ?? {}));
  const log = py.runPython(`
_next_environment = json.load(open("${DIR}/next_environment.json"))
_run_cycle(${history ? "True" : "False"}, _next_environment["strength"] if _next_environment else None, _next_environment["name"] if _next_environment else None, json.load(open("${DIR}/scandals.json")), ${scandals ? "True" : "False"})
`) as string;
  return { history: py.FS.readFile(path), log };
}

export async function gzip(data: Uint8Array): Promise<Blob> {
  return new Response(new Blob([data as BlobPart]).stream().pipeThrough(new CompressionStream("gzip"))).blob();
}
export async function gunzip(blob: Blob): Promise<Uint8Array> {
  // Static hosts may set Content-Encoding:gzip, so fetch already returns decompressed bytes.
  const header = new Uint8Array(await blob.slice(0, 2).arrayBuffer());
  if (header[0] !== 0x1f || header[1] !== 0x8b) return new Uint8Array(await blob.arrayBuffer());
  return new Uint8Array(await new Response(blob.stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
}
