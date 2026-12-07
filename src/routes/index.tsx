import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useRef, useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { AuthPanel } from "@/components/AuthPanel";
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
import { runCycle, previewEnvironment, prepareElection, forecastElection, runPrimaries, reassignPolitician, type NextEnvironment, type UpcomingMatchup, type ScandalSettings } from "@/lib/pyodide-sim";
import { UpcomingElection } from "@/components/UpcomingElection";
import { VotingReferences } from "@/components/VotingReferences";
import { Slider } from "@/components/ui/slider";
import { loadElections, loadPolitical, slimHistory } from "@/lib/data";
import { getStaySignedIn } from "@/lib/stay-signed-in";
import { useWorld } from "@/lib/world";
import { DEFAULT_WORLD } from "@/lib/worlds";
import { YearPicker } from "@/components/YearPicker";
import { WORLDS, type WorldDef } from "@/lib/worlds";
import { worldRules } from "@/lib/world-quirks";
import { SectionTabs } from "@/components/SectionTabs";
import { Sandbox } from "@/components/Sandbox";
import { Download, Upload, Trash2, Play, Vote, SlidersHorizontal } from "lucide-react";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Election World — Nineteen Worlds & Live Polling" },
      { name: "description", content: "Simulate elections across nineteen worlds, including Tennessee, West Virginia, Wyoming, Maine and New Jersey, with polling, editable environments, popular votes and guest access." },
      { property: "og:title", content: "Election World — Nineteen Worlds & Live Polling" },
      { property: "og:description", content: "Election maps, complete political records and customizable elections across nineteen worlds, with simulated polling and account-free guest play." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Index,
});

function Index() {
  const { user, guest, startGuest, authReady, world, loading, hasSave, applyRaw, ensureRaw, persist, worldDef } = useWorld();
  const [seedHistory, setSeedHistory] = useState<History | null>(null);
  const history = world ?? seedHistory;
  const [busy, setBusy] = useState<string | null>(null);
  const [log, setLog] = useState("");
  const [office, setOffice] = useState<Office>("Representative");
  const [year, setYear] = useState<number | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const [stay, setStay] = useState(true);
  const [mode, setMode] = useState<"standard" | "sandbox">("standard");
  const [signInWorld, setSignInWorld] = useState<WorldDef | null>(null);
  const [nextEnvironment, setNextEnvironment] = useState<NextEnvironment | null>(null);
  const [environmentError, setEnvironmentError] = useState(false);
  const [upcoming, setUpcoming] = useState<UpcomingMatchup[]>([]);
  const [scandals, setScandals] = useState<ScandalSettings>({});
  const [forecastBusy, setForecastBusy] = useState(false);
  const forecastRevision = useRef(0);
  useEffect(() => { setSignInWorld(WORLDS[Math.floor(Math.random() * WORLDS.length)] ?? DEFAULT_WORLD); }, []);
  const fileRef = useRef<HTMLInputElement>(null);
  useEffect(() => { setStay(getStaySignedIn()); }, []);
  useEffect(() => {
    let live = true; setSeedHistory(null);
    Promise.all([loadElections(worldDef), loadPolitical(worldDef)]).then(([elections, political]) => {
      if (live) setSeedHistory({
        ...slimHistory(elections),
        politicians: Object.fromEntries(political.all_officeholders.map((person) => [person.name, person])),
        representatives: political.representatives,
        governors: political.governors,
        senators: political.senators,
        president: political.president,
        vice_president: political.vice_president,
        seat_history: political.seat_history,
      });
    }).catch(() => live && toast.error("Couldn't load the election records"));
    return () => { live = false; };
  }, [worldDef.id]);

  const years = useMemo(() => electionYears(history), [history]);
  useEffect(() => { setYear(years.at(-1) ?? null); }, [years]);

  const races = useMemo(() => (year ? racesFor(history, year, office) : []), [history, year, office]);
  const cityRaces = useMemo(() => cityRaceMap(races, office, worldDef), [races, office, worldDef]);
  const nextYear = history?.year ?? worldDef.firstYear;
  useEffect(() => { setUpcoming([]); setScandals({}); forecastRevision.current++; }, [worldDef.id, history, user?.id, guest]);
  useEffect(() => {
    if (!upcoming.length || !nextEnvironment) return;
    const revision = ++forecastRevision.current;
    setForecastBusy(true);
    const timer = setTimeout(() => {
      forecastElection(worldDef, nextEnvironment, scandals).then((rows) => {
        if (revision === forecastRevision.current) { setUpcoming(rows); setForecastBusy(false); }
      }).catch(() => { if (revision === forecastRevision.current) { setForecastBusy(false); toast.error("Couldn't update the election forecast"); } });
    }, 150);
    return () => { clearTimeout(timer); forecastRevision.current++; };
  }, [worldDef.id, nextEnvironment, scandals, upcoming.length]);
  useEffect(() => {
    let live = true;
    setNextEnvironment(null); setEnvironmentError(false);
    if (!user && !guest) return;
    previewEnvironment(worldDef).then((environment) => {
      if (live) setNextEnvironment(environment);
    }).catch(() => { if (live) setEnvironmentError(true); });
    return () => { live = false; };
  }, [worldDef.id, nextYear, user?.id, guest]);

  async function simulate() {
    if (!upcoming.length) { await prepare(); return; }
    if (!upcoming.every((race) => race.primary_done)) {
      if (!nextEnvironment) return;
      setBusy(`Running ${nextYear} primaries…`);
      try {
        setUpcoming(await runPrimaries(worldDef, nextEnvironment, scandals));
        toast.success(`${nextYear} nominees selected`);
      } catch (e) { toast.error(e instanceof Error ? e.message.split("\n").at(-1) : "Couldn't run the primaries"); }
      finally { setBusy(null); }
      return;
    }
    setBusy(`Simulating ${nextYear} (≈20s)…`);
    await new Promise((r) => setTimeout(r, 50));
    try {
      const bytes = await ensureRaw();
      setBusy(`Simulating ${nextYear} (≈20s)…`);
      if (!nextEnvironment) throw new Error("The next environment is not ready yet");
      const out = await runCycle(worldDef, bytes, nextEnvironment, scandals);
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

  async function prepare() {
    if (!nextEnvironment) return;
    setBusy(`Preparing ${nextYear} matchups…`);
    await new Promise((resolve) => setTimeout(resolve, 50));
    try {
      const bytes = await ensureRaw();
      setUpcoming(await prepareElection(worldDef, bytes, nextEnvironment));
      setScandals({});
    } catch (e) {
      toast.error("Couldn't prepare the election: " + (e instanceof Error ? e.message.split("\n").at(-1) : "Try again"));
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

  if (!user && !guest) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-8 bg-background px-6 text-center">
        <div className="flex h-64 w-full max-w-sm items-center justify-center overflow-hidden animate-in fade-in duration-500">{signInWorld && <div className="w-56"><RegionMap world={signInWorld} cityRaces={{}} selected={null} onSelect={() => {}} /></div>}</div>
        <div className="animate-in fade-in slide-in-from-bottom-2 duration-500">
          <p className="eyebrow">{WORLDS.length} worlds · endless elections</p>
          <h1 className="mt-2 font-display text-5xl font-extrabold">Election World</h1>
          <p className="mx-auto mt-3 max-w-md text-muted-foreground">Your worlds. Their political future.</p>
        </div>
        <div className="w-full max-w-sm animate-in fade-in slide-in-from-bottom-2 duration-500">
          <AuthPanel stay={stay} onStayChange={setStay} />
          <Button variant="outline" className="mt-4 w-full" onClick={startGuest}>Continue as guest</Button>
          <p className="mt-2 text-xs text-muted-foreground">Guest saves stay on this device.</p>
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
            <h1 className="font-display text-4xl font-extrabold sm:text-5xl">Election Simulator</h1>
            {worldRules(worldDef.id).length > 0 && <ul aria-label="World rules" className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">{worldRules(worldDef.id).map((rule) => <li key={rule}>{rule}</li>)}</ul>}
          </div>
          {mode === "standard" && <div className="flex flex-wrap gap-2">
            <Button onClick={simulate} disabled={!!busy || loading || !nextEnvironment || forecastBusy}><Play/>{busy ?? (loading ? "Loading saved world…" : upcoming.length ? upcoming.every((race) => race.primary_done) ? `Run ${nextYear} election` : `Run ${nextYear} primaries` : `Preview ${nextYear} matchups`)}</Button>
            <Button variant="outline" size="icon" title="Import JSON" aria-label="Import JSON" onClick={() => fileRef.current?.click()} disabled={!!busy || loading}><Upload/></Button>
            <Button variant="outline" size="icon" title="Export JSON" aria-label="Export JSON" onClick={exportJson} disabled={!!busy || loading}><Download/></Button>
            <AlertDialog>
              <AlertDialogTrigger asChild><Button variant="outline" size="icon" title="Clear results" aria-label="Clear results" disabled={!hasSave || !!busy}><Trash2/></Button></AlertDialogTrigger>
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
          </div>}
        </header>
        <div className="masthead-rule" />
        <div className="mt-4 inline-flex gap-1 rounded-md bg-muted p-1"><Button variant={mode === "standard" ? "default" : "ghost"} disabled={!!busy} onClick={() => setMode("standard")}><Vote/>Standard</Button><Button variant={mode === "sandbox" ? "default" : "ghost"} disabled={!!busy} onClick={() => setMode("sandbox")}><SlidersHorizontal/>Sandbox</Button></div>

        {mode === "standard" && <section className="mt-5 border-y py-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <label className="text-sm font-semibold">Next environment · {nextYear}</label>
            <output className="font-mono text-sm">{nextEnvironment ? `${nextEnvironment.name} · ${nextEnvironment.strength > 0 ? "+" : ""}${nextEnvironment.strength.toFixed(2)}` : environmentError ? "Environment unavailable" : "Preparing environment…"}</output>
          </div>
          <Slider className="my-4" aria-label="Next election environment" min={-30} max={30} step={.5} disabled={!!busy || loading || !nextEnvironment} value={[nextEnvironment?.strength ?? 0]} onValueChange={(values) => { const strength = values[0]; if (strength !== undefined) setNextEnvironment({ name: "Custom environment", strength }); }}/>
          <div className="flex justify-between font-mono text-xs"><span className="text-rep">R +30</span><span className="text-muted-foreground">Neutral</span><span className="text-dem">D +30</span></div>
          {environmentError && <Button className="mt-2" variant="outline" onClick={() => { setEnvironmentError(false); previewEnvironment(worldDef).then(setNextEnvironment).catch(() => setEnvironmentError(true)); }}>Retry environment</Button>}
          {worldDef.id === "south-carolina" && <p className="mt-3 text-xs text-muted-foreground">President and governors: no term limits.</p>}
        </section>}
        {worldDef.id !== "norcal" && mode === "standard" && <VotingReferences/>}
        {mode === "standard" && upcoming.length > 0 && <UpcomingElection rows={upcoming} scandals={scandals} onAssign={async (seatId, party, name) => { if (!nextEnvironment) return; setBusy("Moving candidate…"); try { const out = await reassignPolitician(worldDef, nextEnvironment, scandals, seatId, party, name); setScandals(out.campaigns); setUpcoming(out.rows); } catch (e) { toast.error(e instanceof Error ? e.message.split("\n").at(-1) : "Could not move politician"); } finally { setBusy(null); } }} year={nextYear} updating={forecastBusy} disabled={!!busy} onChange={(seatId, party, scandal) => setScandals((current) => ({ ...current, [seatId]: { ...current[seatId], [party]: scandal } }))}/>}

        {mode === "sandbox" ? <Sandbox key={worldDef.id} history={history}/> : !history ? (
          <section className="py-20 text-center">
            <p className="font-display text-2xl">{busy ?? "Loading…"}</p>
          </section>
        ) : (
          <>
            <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
              <SectionTabs items={OFFICES.map((value) => ({ value, label: value }))} value={office} onChange={setOffice}/>
              <YearPicker years={years} year={year} onChange={setYear} />
            </div>

            <div className="mt-5">
              {year ? <ElectionResults races={races} cityRaces={cityRaces} office={office} year={year} selected={selected} onSelect={setSelected} world={worldDef} /> : <div className="mx-auto w-full max-w-2xl pt-3"><RegionMap world={worldDef} cityRaces={{}} selected={selected} onSelect={setSelected}/></div>}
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
