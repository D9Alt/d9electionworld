import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useRef, useState } from "react";
import type { User } from "@supabase/supabase-js";
import { toast } from "sonner";
import { supabase } from "@/integrations/supabase/client";
import { lovable } from "@/integrations/lovable/index";
import { Button } from "@/components/ui/button";
import {
  AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription,
  AlertDialogFooter, AlertDialogHeader, AlertDialogTitle, AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { NorCalMap } from "@/components/NorCalMap";
import {
  OFFICES, RATING_VAR, cityRaceMap, electionYears, isValidHistory, racesFor, summarize,
  type History, type Office,
} from "@/lib/elections";
import { runCycle, loadSimulator, gzip, gunzip } from "@/lib/pyodide-sim";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "NorCal Election Simulator — Republic of Northern California" },
      { name: "description", content: "Run election cycles for the Republic of Northern California, with maps of flips and margins for every race." },
      { property: "og:title", content: "NorCal Election Simulator" },
      { property: "og:description", content: "Election maps with flips and margins for every Northern California race." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Index,
});

const LEGEND = ["Solid Blue", "Likely Blue", "Lean Blue", "Very Close Blue", "Very Close Red", "Lean Red", "Likely Red", "Solid Red"];

function Index() {
  const [user, setUser] = useState<User | null>(null);
  const [authReady, setAuthReady] = useState(false);
  // Raw NorCal.json bytes exactly as the simulator wrote them, plus the slim parsed view the maps need.
  const [raw, setRaw] = useState<Uint8Array | null>(null);
  const [history, setHistory] = useState<History | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [log, setLog] = useState("");
  const [office, setOffice] = useState<Office>("Representative");
  const [year, setYear] = useState<number | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const historyText = raw;
  const storagePath = user ? `${user.id}/NorCal.json.gz` : "";

  function applyRaw(bytes: Uint8Array | null) {
    setRaw(bytes);
    if (!bytes) { setHistory(null); return; }
    const parsed = JSON.parse(new TextDecoder().decode(bytes));
    setHistory({ year: parsed.year, election_history: parsed.election_history });
  }

  useEffect(() => {
    const { data } = supabase.auth.onAuthStateChange((_e, s) => setUser(s?.user ?? null));
    supabase.auth.getUser().then(({ data }) => { setUser(data.user); setAuthReady(true); });
    return () => data.subscription.unsubscribe();
  }, []);

  useEffect(() => {
    if (!user) { applyRaw(null); return; }
    loadSimulator().catch(() => {});
    (async () => {
      setBusy("Loading your simulation…");
      try {
        const { data } = await supabase.storage.from("simulations").download(`${user.id}/NorCal.json.gz`);
        if (data) { applyRaw(await gunzip(data)); return; }
        const { data: row } = await supabase.from("simulations").select("history_text").eq("user_id", user.id).maybeSingle();
        applyRaw(row?.history_text ? new TextEncoder().encode(row.history_text) : null);
      } catch { toast.error("Couldn't load your saved simulation"); }
      finally { setBusy(null); }
    })();
  }, [user]);

  const years = useMemo(() => electionYears(history), [history]);
  useEffect(() => { setYear(years.length ? years[years.length - 1]! : null); }, [years]);

  const races = useMemo(() => (year ? racesFor(history, year, office) : []), [history, year, office]);
  const cityRaces = useMemo(() => cityRaceMap(races, office), [races, office]);
  const totals = summarize(races);
  const nextYear = history?.year ?? 2226;

  async function persist(bytes: Uint8Array | null) {
    if (!user) return;
    await supabase.from("simulations").delete().eq("user_id", user.id);
    const { error } = bytes === null
      ? await supabase.storage.from("simulations").remove([storagePath])
      : await supabase.storage.from("simulations").upload(storagePath, await gzip(bytes), { upsert: true, contentType: "application/gzip" });
    if (error) toast.error("Couldn't save to your account");
  }

  async function simulate() {
    setBusy(`Simulating ${nextYear} (≈20s)…`);
    await new Promise((r) => setTimeout(r, 50));
    try {
      const out = await runCycle(raw);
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

  function exportJson() {
    if (!raw) return;
    const url = URL.createObjectURL(new Blob([raw as BlobPart], { type: "application/json" }));
    const a = document.createElement("a");
    a.href = url; a.download = "NorCal.json"; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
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
    } catch { toast.error("That file isn't a NorCal simulator JSON"); }
    finally { setBusy(null); }
  }

  async function clearAll() {
    applyRaw(null); setLog(""); await persist(null);
    toast.success("All results cleared — starting over at 2226");
  }

  if (!authReady) return <div className="min-h-screen bg-background" />;

  if (!user) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-8 bg-background px-6 text-center">
        <div className="w-full max-w-sm"><NorCalMap cityRaces={{}} selected={null} onSelect={() => {}} /></div>
        <div>
          <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">Republic of Northern California</p>
          <h1 className="mt-2 font-display text-5xl font-extrabold">Election Simulator</h1>
          <p className="mt-3 text-muted-foreground">Sign in to run elections, starting in 2226.</p>
        </div>
        <Button size="lg" onClick={async () => {
          const r = await lovable.auth.signInWithOAuth("google", { redirect_uri: window.location.origin });
          if (r.error) toast.error("Google sign-in failed");
        }}>Sign in with Google</Button>
      </main>
    );
  }

  const sel = selected ? cityRaces[selected] : undefined;

  return (
    <main className="mx-auto min-h-screen max-w-6xl bg-background px-4 py-6">
      <header className="flex flex-wrap items-end justify-between gap-4 pb-3">
        <div>
          <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">Republic of Northern California</p>
          <h1 className="font-display text-4xl font-extrabold sm:text-5xl">Election Simulator</h1>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button onClick={simulate} disabled={!!busy}>{busy ?? `Simulate ${nextYear}`}</Button>
          <Button variant="outline" onClick={() => fileRef.current?.click()} disabled={!!busy}>Import JSON</Button>
          <Button variant="outline" onClick={exportJson} disabled={!historyText}>Export JSON</Button>
          <AlertDialog>
            <AlertDialogTrigger asChild><Button variant="outline" disabled={!historyText || !!busy}>Clear</Button></AlertDialogTrigger>
            <AlertDialogContent>
              <AlertDialogHeader>
                <AlertDialogTitle>Clear all results?</AlertDialogTitle>
                <AlertDialogDescription>Every election, politician and year will be deleted and the simulation restarts at 2226. Export first if you want a copy.</AlertDialogDescription>
              </AlertDialogHeader>
              <AlertDialogFooter>
                <AlertDialogCancel>Cancel</AlertDialogCancel>
                <AlertDialogAction onClick={clearAll} className="bg-destructive text-destructive-foreground hover:bg-destructive/90">Clear everything</AlertDialogAction>
              </AlertDialogFooter>
            </AlertDialogContent>
          </AlertDialog>
          <Button variant="ghost" onClick={() => supabase.auth.signOut()}>Sign out</Button>
          <input ref={fileRef} type="file" accept=".json,application/json" className="hidden"
            onChange={(e) => { const f = e.target.files?.[0]; if (f) importJson(f); e.target.value = ""; }} />
        </div>
      </header>
      <div className="masthead-rule" />

      {!history ? (
        <section className="py-20 text-center">
          <p className="font-display text-2xl">No elections yet.</p>
          <p className="mt-2 text-muted-foreground">Press “Simulate 2226” to run the first cycle, or import a saved NorCal.json.</p>
        </section>
      ) : (
        <>
          <nav className="mt-4 flex flex-wrap items-center gap-2">
            {OFFICES.map((o) => (
              <Button key={o} size="sm" variant={o === office ? "default" : "outline"} onClick={() => setOffice(o)}>{o}</Button>
            ))}
            <span className="mx-2 h-5 w-px bg-border" />
            <div className="flex flex-wrap gap-1">
              {years.map((y) => (
                <Button key={y} size="sm" variant={y === year ? "secondary" : "ghost"} className="font-mono" onClick={() => setYear(y)}>{y}</Button>
              ))}
            </div>
          </nav>

          <section className="mt-5 grid gap-6 lg:grid-cols-[1.1fr_1fr]">
            <div>
              <div className="flex items-baseline justify-between font-mono text-sm">
                <span className="text-dem font-semibold">D {totals.dem}{totals.flipsD ? ` (+${totals.flipsD} flips)` : ""}</span>
                <span className="text-muted-foreground">{office} · {year}</span>
                <span className="text-rep font-semibold">R {totals.rep}{totals.flipsR ? ` (+${totals.flipsR} flips)` : ""}</span>
              </div>
              <div className="mt-2 rounded-sm border bg-card p-3">
                <NorCalMap cityRaces={cityRaces} selected={selected} onSelect={setSelected} />
              </div>
              <div className="mt-3 grid grid-cols-4 gap-1 text-[10px] sm:text-xs">
                {LEGEND.map((l) => (
                  <div key={l} className="flex items-center gap-1">
                    <span className="h-3 w-3 shrink-0 border border-foreground/40" style={{ background: RATING_VAR[l] }} />{l}
                  </div>
                ))}
              </div>
              <p className="mt-2 text-xs text-muted-foreground">Striped = seat flipped from the previous election. Labels show winner and margin. Pale = no race this year. Tap a city for details.</p>
              {sel && (
                <div className="mt-3 rounded-sm border bg-card p-3 text-sm">
                  <p className="font-display text-lg">{selected} — {sel.seatId.replace(" | ", ": ")}</p>
                  <RaceLine r={sel} />
                </div>
              )}
            </div>

            <div className="overflow-hidden rounded-sm border bg-card">
              <table className="w-full text-sm">
                <thead className="bg-muted text-left font-mono text-xs uppercase">
                  <tr><th className="p-2">Seat</th><th className="p-2">Winner</th><th className="p-2 text-right">Margin</th></tr>
                </thead>
                <tbody>
                  {races.sort((a, b) => a.seat.localeCompare(b.seat)).map((r) => (
                    <tr key={r.seatId} className="border-t">
                      <td className="p-2">
                        <span className="mr-2 inline-block h-2.5 w-2.5" style={{ background: RATING_VAR[r.rating] }} />
                        {r.seat}
                        {r.flipped && <span className="ml-2 rounded-sm bg-accent px-1 font-mono text-[10px] font-semibold">FLIP</span>}
                        {r.election_type && r.election_type !== "Regular" && <span className="ml-1 font-mono text-[10px] text-muted-foreground">{r.election_type}</span>}
                      </td>
                      <td className="p-2">{r.winner ?? "—"} <span className={r.winner_party === "Democrat" ? "text-dem" : "text-rep"}>({r.winner_party?.[0]})</span></td>
                      <td className="p-2 text-right font-mono">{r.margin.toFixed(1)}%</td>
                    </tr>
                  ))}
                  {!races.length && <tr><td colSpan={3} className="p-4 text-center text-muted-foreground">No {office.toLowerCase()} races in {year}.</td></tr>}
                </tbody>
              </table>
            </div>
          </section>

          {log && (
            <details className="mt-6 rounded-sm border bg-card p-3">
              <summary className="cursor-pointer font-mono text-sm">Simulator output</summary>
              <pre className="mt-2 max-h-96 overflow-auto whitespace-pre-wrap font-mono text-xs">{log}</pre>
            </details>
          )}
        </>
      )}
    </main>
  );
}

function RaceLine({ r }: { r: ReturnType<typeof racesFor>[number] }) {
  return (
    <div className="mt-1 space-y-1">
      <p className="text-muted-foreground">{r.rating}{r.flipped ? ` · FLIP from ${r.previousParty}` : ""} · {r.incumbent_status}</p>
      {r.candidates.filter(Boolean).map((c) => (
        <div key={c!.name} className="flex justify-between font-mono text-xs">
          <span>{c!.name === r.winner ? "✓ " : ""}{c!.name} ({c!.party?.[0]}) · {c!.city}</span>
          <span>{c!.percent?.toFixed(1)}%</span>
        </div>
      ))}
    </div>
  );
}
