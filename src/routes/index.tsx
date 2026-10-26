import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useRef, useState } from "react";
import type { User } from "@supabase/supabase-js";
import { toast } from "sonner";
import { supabase } from "@/integrations/supabase/client";
import { lovable } from "@/integrations/lovable/index";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import {
  AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription,
  AlertDialogFooter, AlertDialogHeader, AlertDialogTitle, AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { AppNav } from "@/components/AppNav";
import { ElectionResults } from "@/components/ElectionResults";
import { NorCalMap } from "@/components/NorCalMap";
import {
  OFFICES, cityRaceMap, electionYears, isValidHistory, racesFor,
  type History, type Office,
} from "@/lib/elections";
import { runCycle, loadSimulator, gzip, gunzip } from "@/lib/pyodide-sim";
import { loadElections, loadSeedBytes, slimHistory } from "@/lib/data";
import { applyStaySignedIn, getStaySignedIn, setStaySignedIn } from "@/lib/stay-signed-in";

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

function Index() {
  const [user, setUser] = useState<User | null>(null);
  const [authReady, setAuthReady] = useState(false);
  // Raw NorCal.json bytes exactly as the simulator wrote them; null = not fetched yet (view shows the seed's slim elections).
  const [raw, setRaw] = useState<Uint8Array | null>(null);
  const [history, setHistory] = useState<History | null>(null);
  const [hasSave, setHasSave] = useState(false);
  const [busy, setBusy] = useState<string | null>(null);
  const [log, setLog] = useState("");
  const [office, setOffice] = useState<Office>("Representative");
  const [year, setYear] = useState<number | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const [stay, setStay] = useState(true);
  const fileRef = useRef<HTMLInputElement>(null);
  const rawRef = useRef<Uint8Array | null>(null);
  const storagePath = user ? `${user.id}/NorCal.json.gz` : "";

  function applyRaw(bytes: Uint8Array | null) {
    rawRef.current = bytes;
    setRaw(bytes);
    if (!bytes) return;
    const parsed = JSON.parse(new TextDecoder().decode(bytes));
    setHistory({ year: parsed.year, election_history: parsed.election_history });
  }

  useEffect(() => {
    applyStaySignedIn();
    setStay(getStaySignedIn());
    const { data } = supabase.auth.onAuthStateChange((_e, s) => setUser(s?.user ?? null));
    supabase.auth.getUser().then(({ data }) => { setUser(data.user); setAuthReady(true); });
    return () => data.subscription.unsubscribe();
  }, []);

  useEffect(() => {
    if (!user) { applyRaw(null); setHistory(null); setHasSave(false); return; }
    loadSimulator().catch(() => {});
    (async () => {
      setBusy("Loading your simulation…");
      try {
        const { data } = await supabase.storage.from("simulations").download(`${user.id}/NorCal.json.gz`);
        if (data) { applyRaw(await gunzip(data)); setHasSave(true); return; }
        const { data: row } = await supabase.from("simulations").select("history_text").eq("user_id", user.id).maybeSingle();
        if (row?.history_text) { applyRaw(new TextEncoder().encode(row.history_text)); setHasSave(true); return; }
        // No save yet: show the built-in 2026–2224 history instantly; the full seed loads only when needed.
        setHistory(slimHistory(await loadElections()));
        setHasSave(false);
      } catch { toast.error("Couldn't load your saved simulation"); }
      finally { setBusy(null); }
    })();
  }, [user]);

  const years = useMemo(() => electionYears(history), [history]);
  useEffect(() => { setYear(years.length ? years[years.length - 1]! : null); }, [years]);

  const races = useMemo(() => (year ? racesFor(history, year, office) : []), [history, year, office]);
  const cityRaces = useMemo(() => cityRaceMap(races, office), [races, office]);
  const nextYear = history?.year ?? 2226;

  /** Full simulation bytes — from memory, or fetched from the seed on first use. */
  async function ensureRaw(): Promise<Uint8Array> {
    if (rawRef.current) return rawRef.current;
    setBusy("Loading the full world data (one time)…");
    const bytes = await loadSeedBytes();
    rawRef.current = bytes;
    setRaw(bytes);
    return bytes;
  }

  async function persist(bytes: Uint8Array | null) {
    if (!user) return;
    await supabase.from("simulations").delete().eq("user_id", user.id);
    const { error } = bytes === null
      ? await supabase.storage.from("simulations").remove([storagePath])
      : await supabase.storage.from("simulations").upload(storagePath, await gzip(bytes), { upsert: true, contentType: "application/gzip" });
    if (error) toast.error("Couldn't save to your account");
    else setHasSave(bytes !== null);
  }

  async function simulate() {
    setBusy(`Simulating ${nextYear} (≈20s)…`);
    await new Promise((r) => setTimeout(r, 50));
    try {
      const bytes = await ensureRaw();
      setBusy(`Simulating ${nextYear} (≈20s)…`);
      const out = await runCycle(bytes);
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
    try {
      const bytes = await ensureRaw();
      const url = URL.createObjectURL(new Blob([bytes as BlobPart], { type: "application/json" }));
      const a = document.createElement("a");
      a.href = url; a.download = "NorCal.json"; a.click();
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
    } catch { toast.error("That file isn't a NorCal simulator JSON"); }
    finally { setBusy(null); }
  }

  async function clearAll() {
    applyRaw(null);
    setLog("");
    await persist(null);
    setHistory(slimHistory(await loadElections()));
    toast.success("Your saved results were cleared — back to the 2026–2224 history, next election 2226");
  }

  if (!authReady) return <div className="min-h-screen bg-background" />;

  if (!user) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-8 bg-background px-6 text-center">
        <div className="w-full max-w-sm animate-in fade-in duration-500"><NorCalMap cityRaces={{}} selected={null} onSelect={() => {}} /></div>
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
            <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">Republic of Northern California</p>
            <h1 className="font-display text-4xl font-extrabold sm:text-5xl">Election Simulator</h1>
          </div>
          <div className="flex flex-wrap gap-2">
            <Button onClick={simulate} disabled={!!busy}>{busy ?? `Simulate ${nextYear}`}</Button>
            <Button variant="outline" onClick={() => fileRef.current?.click()} disabled={!!busy}>Import JSON</Button>
            <Button variant="outline" onClick={exportJson} disabled={!!busy}>Export JSON</Button>
            <AlertDialog>
              <AlertDialogTrigger asChild><Button variant="outline" disabled={!hasSave || !!busy}>Clear</Button></AlertDialogTrigger>
              <AlertDialogContent>
                <AlertDialogHeader>
                  <AlertDialogTitle>Clear your saved results?</AlertDialogTitle>
                  <AlertDialogDescription>Your simulated elections after 2224 will be deleted and you’ll be back at the built-in 2026–2224 history, with the next election in 2226. Export first if you want a copy.</AlertDialogDescription>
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
              <div className="flex flex-wrap gap-1">
                {years.map((y) => (
                  <Button key={y} size="sm" variant={y === year ? "secondary" : "ghost"} className="font-mono" onClick={() => setYear(y)}>{y}</Button>
                ))}
              </div>
            </nav>

            <div className="mt-5">
              {year && <ElectionResults races={races} cityRaces={cityRaces} office={office} year={year} selected={selected} onSelect={setSelected} />}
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
