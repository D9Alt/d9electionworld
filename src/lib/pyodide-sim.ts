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
    const [sim, builder, sandbox, cultural, controls, ...extraFiles] = await Promise.all([
      fetch(world.simFile).then((r) => r.text()),
      world.builderFile ? fetch(world.builderFile).then((r) => r.text()) : Promise.resolve(null),
      fetch("/sim/sandbox.py").then((r) => r.text()),
      fetch("/sim/cultural_names.py").then((r) => r.text()),
      fetch("/sim/election_controls.py").then((r) => r.text()),
      ...extras.map((f) => fetch(f.url).then((r) => r.text())),
    ]);
    py.FS.writeFile(`${DIR}/${world.moduleName}.py`, sim);
    py.FS.writeFile(`${DIR}/sandbox.py`, sandbox);
    py.FS.writeFile(`${DIR}/cultural_names.py`, cultural);
    py.FS.writeFile(`${DIR}/election_controls.py`, controls);
    if (builder && world.builderModule) py.FS.writeFile(`${DIR}/${world.builderModule}.py`, builder);
    extras.forEach((f, i) => {
      const content = extraFiles[i];
      if (content !== undefined) py.FS.writeFile(`${DIR}/${f.name}`, content);
    });
    const history = `${DIR}/${world.historyName}`;
    py.runPython(`
import sys, io, os, contextlib, importlib
sys.path.insert(0, "${DIR}")
import ${world.moduleName}
import sandbox, cultural_names, election_controls, json
cultural_names.install(${world.moduleName}, "${world.id}")
def _run_cycle(has_history, environment=None, environment_name=None):
    if not has_history and os.path.exists("${history}"):
        os.remove("${history}")
    importlib.reload(${world.moduleName})
    cultural_names.install(${world.moduleName}, "${world.id}")
    ${world.moduleName}.PROPERTY_OPTIONS["skip"] = False
    ${world.moduleName}.HISTORY_FILE = "${history}"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        election_controls.run(${world.moduleName}, lambda: ${world.moduleName}.main("ideology-and-elections"), environment, environment_name)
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
}
export interface SandboxSeat {
  seatId: string; office: RaceView["office"]; seat: string; cities: string[];
  candidates: SandboxCandidate[]; previousParty: string | null; incumbentIndex: number | null;
}

/** Compact personal political state only; never substitute seed records for a loaded world. */
function sandboxSource(history: History | null, year: number) {
  const source = { year } as Record<string, unknown>;
  for (const key of ["politicians", "representatives", "governors", "senators", "president", "vice_president", "election_history", "seat_history"]) {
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
  const races: RaceView[] = JSON.parse(py.runPython(`json.dumps(sandbox.evaluate(${world.moduleName}, _sandbox_source, json.load(open("${DIR}/sandbox_roster.json")), ${environment}, ${seed}))`) as string);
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

export async function previewEnvironment(world: WorldDef): Promise<NextEnvironment> {
  const py = await loadSimulator(world);
  return JSON.parse(py.runPython(`json.dumps(election_controls.preview_environment(${world.moduleName}))`) as string);
}

export async function runCycle(world: WorldDef, history: Uint8Array | null, environment?: NextEnvironment): Promise<{ history: Uint8Array; log: string }> {
  const py = await loadSimulator(world);
  const path = `${DIR}/${world.historyName}`;
  if (history) py.FS.writeFile(path, history);
  py.FS.writeFile(`${DIR}/next_environment.json`, JSON.stringify(environment ?? null));
  const log = py.runPython(`
_next_environment = json.load(open("${DIR}/next_environment.json"))
_run_cycle(${history ? "True" : "False"}, _next_environment["strength"] if _next_environment else None, _next_environment["name"] if _next_environment else None)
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
