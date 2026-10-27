// Runs the user's original Python simulator + property builder unchanged, in the browser via Pyodide.
const PYODIDE_VERSION = "0.26.4";
const BASE = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const DIR = "/home/pyodide";
const HISTORY = `${DIR}/NorCal.json`;

type Py = {
  runPython: (code: string) => unknown;
  FS: {
    writeFile: (p: string, d: string | Uint8Array) => void;
    readFile: (p: string) => Uint8Array;
  };
};

let ready: Promise<Py> | null = null;

function loadScript(src: string) {
  return new Promise<void>((res, rej) => {
    const s = document.createElement("script");
    s.src = src;
    s.onload = () => res();
    s.onerror = () => rej(new Error("Could not load the simulator engine"));
    document.head.appendChild(s);
  });
}

export function loadSimulator(): Promise<Py> {
  if (ready) return ready;
  ready = (async () => {
    await loadScript(BASE + "pyodide.js");
    const py = (await (window as unknown as { loadPyodide: (o: object) => Promise<Py> }).loadPyodide({ indexURL: BASE })) as Py;
    const [sim, builder] = await Promise.all([
      fetch("/sim/NorCal_Simulator_Full.py").then((r) => r.text()),
      fetch("/sim/norcal_property_builder.py").then((r) => r.text()),
    ]);
    py.FS.writeFile(`${DIR}/norcal_sim.py`, sim);
    py.FS.writeFile(`${DIR}/norcal_property_builder.py`, builder);
    py.runPython(`
import sys, io, os, contextlib, importlib
sys.path.insert(0, "${DIR}")
import norcal_sim
def _run_cycle(has_history):
    if not has_history and os.path.exists("${HISTORY}"):
        os.remove("${HISTORY}")
    importlib.reload(norcal_sim)
    norcal_sim.PROPERTY_OPTIONS["skip"] = False
    norcal_sim.HISTORY_FILE = "${HISTORY}"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        norcal_sim.main("ideology-and-elections")
    return buf.getvalue()
`);
    return py;
  })();
  ready.catch(() => (ready = null));
  return ready;
}

/** Runs one election cycle (elections + property update). Input/output are the raw NorCal.json bytes exactly as the simulator writes them. */
export async function runCycle(history: Uint8Array | null): Promise<{ history: Uint8Array; log: string }> {
  const py = await loadSimulator();
  if (history) py.FS.writeFile(HISTORY, history);
  const log = py.runPython(`_run_cycle(${history ? "True" : "False"})`) as string;
  return { history: py.FS.readFile(HISTORY), log };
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
