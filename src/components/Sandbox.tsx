import { DemographicDetails } from "@/components/DemographicDetails";
import { displaySeatLabel } from "@/lib/display-names";
import { useEffect, useMemo, useRef, useState } from "react";
import { Download, RotateCcw, Shuffle } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Slider } from "@/components/ui/slider";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useWorld } from "@/lib/world";
import { createSandbox, evaluateSandbox, generateSandboxName, type SandboxSeat } from "@/lib/pyodide-sim";
import { cityRaceMap, OFFICES, type History, type Office, type RaceView } from "@/lib/elections";
import { ElectionResults } from "./ElectionResults";
import { SectionTabs } from "./SectionTabs";

export function Sandbox({ history }: { history: History | null }) {
  const { worldDef } = useWorld();
  const [environment, setEnvironment] = useState(0);
  const [seed, setSeed] = useState(1);
  const [seats, setSeats] = useState<SandboxSeat[]>([]);
  const [races, setRaces] = useState<RaceView[]>([]);
  const [office, setOffice] = useState<Office>("Representative");
  const [seatId, setSeatId] = useState("");
  const [selected, setSelected] = useState<string | null>(null);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);
  const revision = useRef(0);
  useEffect(() => {
    let live = true;
    setBusy(true); setError(""); setSeats([]); setRaces([]); setEnvironment(0);
    createSandbox(worldDef, history, seed).then((roster) => { if (live) { setSeats(roster); setSeatId(roster[0]?.seatId ?? ""); } }).catch((e) => { if (live) { setError(e instanceof Error ? e.message.split("\n").at(-1) ?? "Couldn't load sandbox" : "Couldn't load sandbox"); setBusy(false); } });
    return () => { live = false; };
  }, [worldDef.id, history, seed, retry]);
  useEffect(() => {
    if (!seats.length) return;
    const current = ++revision.current;
    setBusy(true);
    const timer = setTimeout(() => {
      evaluateSandbox(worldDef, seats, environment, seed).then((result) => {
        if (revision.current === current) { setRaces(result); setBusy(false); setError(""); }
      }).catch(() => { if (revision.current === current) { setError("Couldn't update the sandbox results."); setBusy(false); } });
    }, 100);
    return () => { clearTimeout(timer); revision.current++; };
  }, [worldDef.id, seats, environment, seed]);
  const shown = useMemo(() => races.filter((race) => race.office === office), [races, office]);
  const cityRaces = useMemo(() => cityRaceMap(shown, office, worldDef), [shown, office, worldDef]);
  const editableSeats = seats.filter((seat) => seat.office === office);
  const seat = seats.find((entry) => entry.seatId === seatId) ?? editableSeats[0];
  function changeOffice(value: Office) { setOffice(value); setSelected(null); setSeatId(seats.find((entry) => entry.office === value)?.seatId ?? ""); }
  function edit(index: number, patch: { name?: string; quality?: number; culture?: string; fundraising?: number }) {
    if (!seat) return;
    setSeats((rows) => rows.map((row) => row.seatId === seat.seatId ? { ...row, candidates: row.candidates.map((candidate, i) => i === index ? { ...candidate, ...patch } : candidate) } : row));
  }
  async function rename(index: number) {
    const candidate = seat?.candidates[index];
    if (!candidate || !seat) return;
    const target = seat.seatId;
    try {
      const name = await generateSandboxName(worldDef, candidate.culture, candidate.home_city, Date.now());
      setSeats((rows) => rows.map((row) => row.seatId === target ? { ...row, candidates: row.candidates.map((person, i) => i === index ? { ...person, name } : person) } : row));
    } catch { toast.error("Couldn't generate a name"); }
  }
  function download() {
    const data = { mode: "sandbox", world: worldDef.id, year: history?.year ?? worldDef.firstYear, environment, seed, races };
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
    const link = document.createElement("a"); link.href = url; link.download = `${worldDef.id}-sandbox.json`; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  return <section className="pt-5">
    <div className="flex flex-wrap items-center justify-between gap-3 border-b pb-4"><div><h2 className="font-display text-2xl font-bold">Sandbox</h2><p className="mt-1 text-xs text-muted-foreground">Current incumbents · random challengers · saved world unchanged</p></div><div className="flex gap-2"><span role="status" className="self-center text-xs text-muted-foreground">{busy ? "Updating…" : `${races.length} races live`}</span><Button variant="outline" size="icon" title="New candidates" aria-label="New candidates" onClick={() => setSeed((value) => value + 1)}><Shuffle/></Button><Button variant="outline" size="icon" title="Reset environment" aria-label="Reset environment" onClick={() => setEnvironment(0)}><RotateCcw/></Button><Button variant="outline" size="icon" title="Export sandbox results" aria-label="Export sandbox results" disabled={busy || !races.length} onClick={download}><Download/></Button></div></div>
    {error && <div role="alert" className="flex items-center gap-3 py-4 text-sm text-destructive">{error}<Button variant="outline" onClick={() => setRetry((value) => value + 1)}>Retry</Button></div>}
    <div className="grid gap-6 border-b py-6 lg:grid-cols-[1fr_2fr]">
      <div><div className="flex justify-between"><label className="text-sm font-semibold">National environment</label><output className={`font-mono font-semibold ${environment > 0 ? "text-dem" : environment < 0 ? "text-rep" : "text-muted-foreground"}`}>{environment > 0 ? "+" : ""}{environment}</output></div><Slider className="my-5" aria-label="National environment" min={-30} max={30} step={.5} value={[environment]} onValueChange={(value) => setEnvironment(value[0] ?? 0)}/><div className="flex justify-between font-mono text-xs"><span className="text-rep">R +30</span><span className="text-muted-foreground">Neutral</span><span className="text-dem">D +30</span></div></div>
      <div className="min-w-0"><Select value={seat?.seatId ?? ""} onValueChange={setSeatId}><SelectTrigger aria-label="Edit race" className="w-full"><SelectValue placeholder="Loading candidates…"/></SelectTrigger><SelectContent>{editableSeats.map((row) => <SelectItem key={row.seatId} value={row.seatId}>{displaySeatLabel(row.seat)}</SelectItem>)}</SelectContent></Select>
        <div className="mt-4 grid gap-5 sm:grid-cols-2">{seat?.candidates.map((candidate, index) => <div key={`${seat.seatId}:${index}`} className="min-w-0"><p className={`mb-2 text-xs font-semibold ${candidate.party === "Democrat" ? "text-dem" : "text-rep"}`}>{candidate.party}{candidate.isIncumbent ? " · Incumbent" : " · Challenger"}</p><div className="flex gap-2"><Input aria-label={`${candidate.party} candidate name`} value={candidate.name} onChange={(e) => edit(index, { name: e.target.value })} className="min-w-0"/><Button variant="ghost" size="icon" title="Generate candidate name" aria-label={`Generate ${candidate.party} name`} onClick={() => rename(index)}><Shuffle/></Button></div><div className="mt-3 flex items-center justify-between text-xs"><label>Quality</label><span className="font-mono">{candidate.quality}</span></div><Slider className="my-3" aria-label={`${candidate.party} quality`} min={0} max={100} step={1} value={[candidate.quality]} onValueChange={(value) => edit(index, { quality: value[0] ?? 50 })}/><DemographicDetails person={candidate} compact/><label className="mt-3 mb-1 block text-xs">Funds raised · USD</label><Input aria-label={`${candidate.party} sandbox fundraising`} type="number" min={0} max={1000000000} step={1000} value={candidate.fundraising ?? 0} onChange={(e) => { const value = Number(e.target.value); if (Number.isFinite(value)) edit(index, { fundraising: Math.min(1000000000, Math.max(0, value)) }); }}/><Select value={candidate.culture} onValueChange={(culture) => edit(index, { culture })}><SelectTrigger aria-label={`${candidate.party} name culture`} className="h-8 text-xs"><SelectValue/></SelectTrigger><SelectContent>{[...new Set(["Standard", "Acadian", "Pennsylvania Dutch", "Hispanic", "Navajo", candidate.culture])].map((culture) => <SelectItem key={culture} value={culture}>{culture}</SelectItem>)}</SelectContent></Select></div>)}</div>
      </div>
    </div>
    <SectionTabs items={OFFICES.map((value) => ({ value, label: value }))} value={office} onChange={changeOffice}/>
    <div className="mt-5">{races.length ? <ElectionResults world={worldDef} races={shown} cityRaces={cityRaces} office={office} year={history?.year ?? worldDef.firstYear} selected={selected} onSelect={(city) => { setSelected(city); const race = cityRaces[city]; if (race) setSeatId(race.seatId); }}/> : !error && <p className="py-16 text-center text-muted-foreground">Preparing candidates…</p>}</div>
  </section>;
}