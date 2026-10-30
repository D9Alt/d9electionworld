// Runs the user's original Python simulators + property builders unchanged, in the browser via Pyodide.
import type { WorldDef } from "./worlds";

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
    const [sim, builder, ...extraFiles] = await Promise.all([
      fetch(world.simFile).then((r) => r.text()),
      world.builderFile ? fetch(world.builderFile).then((r) => r.text()) : Promise.resolve(null),
      ...extras.map((f) => fetch(f.url).then((r) => r.text())),
    ]);
    py.FS.writeFile(`${DIR}/${world.moduleName}.py`, sim);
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
def _run_cycle(has_history):
    if not has_history and os.path.exists("${history}"):
        os.remove("${history}")
    importlib.reload(${world.moduleName})
    ${world.moduleName}.PROPERTY_OPTIONS["skip"] = False
    ${world.moduleName}.HISTORY_FILE = "${history}"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ${world.moduleName}.main("ideology-and-elections")
    return buf.getvalue()
`);
    return py;
  })();
  instances.set(world.id, ready);
  ready.catch(() => instances.delete(world.id));
  return ready;
}

/** Runs one election cycle (elections + property update). Input/output are the raw history bytes exactly as the simulator writes them. */
export async function runCycle(world: WorldDef, history: Uint8Array | null): Promise<{ history: Uint8Array; log: string }> {
  const py = await loadSimulator(world);
  const path = `${DIR}/${world.historyName}`;
  if (history) py.FS.writeFile(path, history);
  const log = py.runPython(`_run_cycle(${history ? "True" : "False"})`) as string;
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
