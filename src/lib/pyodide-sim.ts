// Runs the user's original Python simulator unchanged, in the browser via Pyodide.
const PYODIDE_VERSION = "0.26.4";
const BASE = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;

type Py = {
  runPython: (code: string) => unknown;
  FS: { writeFile: (p: string, d: string) => void; readFile: (p: string, o: { encoding: "utf8" }) => string };
  globals: { set: (k: string, v: unknown) => void };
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
    const src = await fetch("/sim/NorCal_Simulator_Full.py").then((r) => r.text());
    py.FS.writeFile("/home/pyodide/norcal_sim.py", src);
    py.runPython(`
import sys, io, os, json, contextlib, importlib
sys.path.insert(0, "/home/pyodide")
import norcal_sim
def _run_cycle(history_text):
    path = "/home/pyodide/NorCal.json"
    if os.path.exists(path):
        os.remove(path)
    if history_text:
        with open(path, "w", encoding="utf-8") as f:
            f.write(history_text)
    importlib.reload(norcal_sim)
    norcal_sim.PROPERTY_OPTIONS["skip"] = True
    norcal_sim.HISTORY_FILE = path
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        norcal_sim.main("ideology-and-elections")
    with open(path, encoding="utf-8") as f:
        return json.dumps([f.read(), buf.getvalue()])
`);
    return py;
  })();
  ready.catch(() => (ready = null));
  return ready;
}

/** Runs one election cycle. Returns the new NorCal.json text (indent=4, same as the simulator writes) and the printed log. */
export async function runCycle(historyText: string | null): Promise<{ historyText: string; log: string }> {
  const py = await loadSimulator();
  py.globals.set("_input_text", historyText ?? "");
  const out = py.runPython("_run_cycle(_input_text)") as string;
  const [h, log] = JSON.parse(out) as [string, string];
  return { historyText: h, log };
}
