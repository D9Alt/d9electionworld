import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { YearPicker } from "@/components/YearPicker";
import { useWorld } from "@/lib/world";
import { AppNav } from "@/components/AppNav";
import { ElectionResults } from "@/components/ElectionResults";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { OFFICES, cityRaceMap, electionYears, racesFor, type Office } from "@/lib/elections";
import { loadElections, slimHistory, type ElectionsData } from "@/lib/data";

export const Route = createFileRoute("/history")({
  head: () => ({
    meta: [
      { title: "Election History — Election World" },
      { name: "description", content: "Browse the complete election archives of each world, with candidate results, maps, margins and flips." },
      { property: "og:title", content: "Election World — Election History" },
      { property: "og:description", content: "Complete world election archives and newly simulated races, with detailed maps and results." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: HistoryPage,
});

function HistoryPage() {
  const [seed, setData] = useState<ElectionsData | null>(null);
  const { world, worldDef } = useWorld();
  const data = world ?? seed;
  const [office, setOffice] = useState<Office>("Representative");
  const [year, setYear] = useState<number | null>(null);
  const [selected, setSelected] = useState<string | null>(null);

  useEffect(() => {
    let live = true; setData(null);
    loadElections(worldDef).then((d) => { if (live) setData(d); }).catch(() => live && toast.error("Couldn't load the election history"));
    return () => { live = false; };
  }, [worldDef.id]);

  const history = useMemo(() => (data ? slimHistory(data) : null), [data]);
  const years = useMemo(() => electionYears(history), [history]);
  useEffect(() => { setYear((y) => (y && years.includes(y) ? y : years.at(-1) ?? null)); }, [years]);

  const races = useMemo(() => (year ? racesFor(history, year, office) : []), [history, year, office]);
  const cityRaces = useMemo(() => cityRaceMap(races, office, worldDef), [races, office, worldDef]);
  const env = data?.past_elections.find((e) => e.year === year);

  return (
    <div className="min-h-screen bg-background">
      <AppNav />
      <main className="mx-auto max-w-6xl px-4 py-6">
        <header className="pb-3">
          <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">The record books</p>
          <h1 className="font-display text-4xl font-extrabold sm:text-5xl">Election History</h1>
          <p className="mt-1 text-muted-foreground">{worldDef.shortName} · {years[0] ?? "—"}–{years.at(-1) ?? "—"} archive · {years.filter((y) => y >= worldDef.firstYear).length} additional election cycles · {years.length} cycles total</p>
        </header>
        <div className="masthead-rule" />

        {!data ? (
          <div className="mt-6 grid gap-6 lg:grid-cols-[1.1fr_1fr]">
            <Skeleton className="h-96" /><Skeleton className="h-96" />
          </div>
        ) : (
          <>
            <nav className="mt-4 flex flex-wrap items-center gap-2">
              {OFFICES.map((o) => (
                <Button key={o} size="sm" variant={o === office ? "default" : "outline"} onClick={() => setOffice(o)}>{o}</Button>
              ))}
              <span className="mx-2 h-5 w-px bg-border" />
              <YearPicker years={years} year={year} onChange={setYear} />
            </nav>
            {env && (
              <p className="mt-3 font-mono text-xs text-muted-foreground">
                National environment: <span className="font-semibold text-foreground">{env.environment}</span>
                {env.presidential_election_held ? " · presidential year" : ""}
                {env.governor_elections_held ? " · governors elected" : ""}
              </p>
            )}
            <div className="mt-4">
              {year && <ElectionResults races={races} cityRaces={cityRaces} office={office} year={year} selected={selected} onSelect={setSelected} world={worldDef} />}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
