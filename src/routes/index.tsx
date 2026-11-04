import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useRef, useState } from "react";
import { toast } from "sonner";
import { lovable } from "@/integrations/lovable/index";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import {
  AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription,
  AlertDialogFooter, AlertDialogHeader, AlertDialogTitle, AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { AppNav } from "@/components/AppNav";
import { ElectionResults } from "@/components/ElectionResults";
import { RegionMap } from "@/components/RegionMap";
import {
  OFFICES, cityRaceMap, electionYears, isValidHistory, racesFor,
  type History, type Office,
} from "@/lib/elections";
import { runCycle, loadSimulator } from "@/lib/pyodide-sim";
import { loadElections, slimHistory } from "@/lib/data";
import { getStaySignedIn, setStaySignedIn } from "@/lib/stay-signed-in";
import { useWorld } from "@/lib/world";
import { DEFAULT_WORLD } from "@/lib/worlds";
import { YearPicker } from "@/components/YearPicker";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Election World — NorCal, Indiana, Texas, Pennsylvania, Louisiana & Alaska" },
      { name: "description", content: "Simulate elections in Northern California, Indiana, Texas, Pennsylvania, Louisiana and Alaska with detailed maps, political records and JSON saves." },
      { property: "og:title", content: "Election World — Six Election Simulators" },
      { property: "og:description", content: "Run elections across six worlds with candidate percentages, flips, margins and complete political records." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Index,
});

function Index() {
  const { user, authReady, world, loading, hasSave, applyRaw, ensureRaw, persist, worldDef } = useWorld();
  const [seedHistory, setSeedHistory] = useState<History | null>(null);
  const history = world ?? seedHistory;
  const [busy, setBusy] = useState<string | null>(null);
  const [log, setLog] = useState("");
  const [office, setOffice] = useState<Office>("Representative");
  const [year, setYear] = useState<number | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const [stay, setStay] = useState(true);
  const fileRef = useRef<HTMLInputElement>(null);
  useEffect(() => { setStay(getStaySignedIn()); }, []);
  useEffect(() => {
    let live = true; setSeedHistory(null);
    loadElections(worldDef).then((data) => { if (live) setSeedHistory(slimHistory(data)); }).catch(() => live && toast.error("Couldn't load the election records"));
    return () => { live = false; };
  }, [worldDef.id]);
  useEffect(() => { if (user) loadSimulator(worldDef).catch(() => {}); }, [user?.id, worldDef.id]);

  const years = useMemo(() => electionYears(history), [history]);
  useEffect(() => { setYear(years.at(-1) ?? null); }, [years]);

  const races = useMemo(() => (year ? racesFor(history, year, office) : []), [history, year, office]);
  const cityRaces = useMemo(() => cityRaceMap(races, office, worldDef), [races, office, worldDef]);
  const nextYear = history?.year ?? worldDef.firstYear;

  async function simulate() {
    setBusy(`Simulating ${nextYear} (≈20s)…`);
    await new Promise((r) => setTimeout(r, 50));
    try {
      const bytes = await ensureRaw();
      setBusy(`Simulating ${nextYear} (≈20s)…`);
      const out = await runCycle(worldDef, bytes);
      applyRaw(out.history);
      setLog(out.log);
      setBusy("Saving…");
      await persist(out.history);
      toast.success(`${nextYear} elections complete`);
    } catch (e) {
      console.error(e);
      toast.error("The simulation failed: " + (e instanceof Error ? e.message.split("\n").slice(-2).join(" ") : ""));
    } finally { setBusy(null); }
  }

  async function exportJson() {
    setBusy("Preparing export…");
    try {
      const bytes = await ensureRaw();
      const url = URL.createObjectURL(new Blob([bytes as BlobPart], { type: "application/json" }));
      const a = document.createElement("a");
      a.href = url; a.download = worldDef.historyName; a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch { toast.error("Couldn't prepare the export"); }
    finally { setBusy(null); }
  }

  async function importJson(file: File) {
    setBusy("Importing…");
    try {
      const bytes = new Uint8Array(await file.arrayBuffer());
      const parsed = JSON.parse(new TextDecoder().decode(bytes));
      if (!isValidHistory(parsed)) throw new Error();
      applyRaw(bytes);
      setLog("");
      await persist(bytes);
      toast.success(`Imported — next election is ${parsed.year}`);
    } catch (e) { toast.error("Import failed: " + (e instanceof Error ? e.message : "Check the file and try again")); }
    finally { setBusy(null); }
  }

  async function clearAll() {
    setBusy("Clearing…");
    try {
      await persist(null);
      applyRaw(null);
      setLog("");
      toast.success(`Saved world cleared — next election ${worldDef.firstYear}`);
    } catch { toast.error("Couldn't clear your saved world"); }
    finally { setBusy(null); }
  }

  if (!authReady) return <div className="min-h-screen bg-background" />;

  if (!user) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-8 bg-background px-6 text-center">
        <div className="w-full max-w-sm animate-in fade-in duration-500"><RegionMap world={DEFAULT_WORLD} cityRaces={{}} selected={null} onSelect={() => {}} /></div>
        <div className="animate-in fade-in slide-in-from-bottom-2 duration-500">
          <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">Republic of Northern California</p>
          <h1 className="mt-2 font-display text-5xl font-extrabold">Election Simulator</h1>
          <p className="mt-3 text-muted-foreground">A century of elections is already in the books — 2026 to 2224. Sign in to simulate what happens next, starting in 2226.</p>
        </div>
        <div className="flex flex-col items-center gap-3 animate-in fade-in slide-in-from-bottom-2 duration-500">
          <Button size="lg" onClick={async () => {
            setStaySignedIn(stay);
            const r = await lovable.auth.signInWithOAuth("google", { redirect_uri: window.location.origin });
            if (r.error) toast.error("Google sign-in failed");
          }}>Sign in with Google</Button>
          <label className="flex cursor-pointer items-center gap-2 text-sm text-muted-foreground">
            <Checkbox checked={stay} onCheckedChange={(v) => setStay(v === true)} />
            Stay signed in on this device
          </label>
        </div>
      </main>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      <AppNav />
      <main className="mx-auto max-w-6xl px-4 py-6">
        <header className="flex flex-wrap items-end justify-between gap-4 pb-3">
          <div>
            <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">{worldDef.name}</p>
            <h1 className="font-display text-4xl font-extrabold sm:text-5xl">Election Simulator{worldDef.beta && <span className="ml-3 align-middle rounded-sm bg-accent px-2 py-1 font-mono text-sm font-semibold">BETA</span>}</h1>
          </div>
          <div className="flex flex-wrap gap-2">
            <Button onClick={simulate} disabled={!!busy || loading}>{busy ?? (loading ? "Loading saved world…" : `Simulate ${nextYear}`)}</Button>
            <Button variant="outline" onClick={() => fileRef.current?.click()} disabled={!!busy || loading}>Import JSON</Button>
            <Button variant="outline" onClick={exportJson} disabled={!!busy || loading}>Export JSON</Button>
            <AlertDialog>
              <AlertDialogTrigger asChild><Button variant="outline" disabled={!hasSave || !!busy}>Clear</Button></AlertDialogTrigger>
              <AlertDialogContent>
                <AlertDialogHeader>
                  <AlertDialogTitle>Clear your saved results?</AlertDialogTitle>
                  <AlertDialogDescription>Your simulated elections in {worldDef.name} will be deleted and you’ll be back at the built-in history, with the next election in {worldDef.firstYear}. Export first if you want a copy.</AlertDialogDescription>
                </AlertDialogHeader>
                <AlertDialogFooter>
                  <AlertDialogCancel>Cancel</AlertDialogCancel>
                  <AlertDialogAction onClick={clearAll} className="bg-destructive text-destructive-foreground hover:bg-destructive/90">Clear my results</AlertDialogAction>
                </AlertDialogFooter>
              </AlertDialogContent>
            </AlertDialog>
            <input ref={fileRef} type="file" accept=".json,application/json" className="hidden"
              onChange={(e) => { const f = e.target.files?.[0]; if (f) importJson(f); e.target.value = ""; }} />
          </div>
        </header>
        <div className="masthead-rule" />

        {!history ? (
          <section className="py-20 text-center">
            <p className="font-display text-2xl">{busy ?? "Loading…"}</p>
          </section>
        ) : (
          <>
            <nav className="mt-4 flex flex-wrap items-center gap-2">
              {OFFICES.map((o) => (
                <Button key={o} size="sm" variant={o === office ? "default" : "outline"} onClick={() => setOffice(o)}>{o}</Button>
              ))}
              <span className="mx-2 h-5 w-px bg-border" />
              <YearPicker years={years} year={year} onChange={setYear} />
            </nav>

            <div className="mt-5">
              {year && <ElectionResults races={races} cityRaces={cityRaces} office={office} year={year} selected={selected} onSelect={setSelected} world={worldDef} />}
            </div>

            {log && (
              <details className="mt-6 rounded-sm border bg-card p-3">
                <summary className="cursor-pointer font-mono text-sm">Simulator output</summary>
                <pre className="mt-2 max-h-96 overflow-auto whitespace-pre-wrap font-mono text-xs">{log}</pre>
              </details>
            )}
          </>
        )}
      </main>
    </div>
  );
}
