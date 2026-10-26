import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { AppNav } from "@/components/AppNav";
import { Skeleton } from "@/components/ui/skeleton";
import { loadElections, loadPolitical, type ElectionsData, type PoliticalData } from "@/lib/data";

export const Route = createFileRoute("/politics")({
  head: () => ({
    meta: [
      { title: "Political History of Northern California — NorCal Election Simulator" },
      { name: "description", content: "Two centuries of Northern California politics: presidents, governors, party control and the national mood, 2026–2224." },
      { property: "og:title", content: "Political History of Northern California" },
      { property: "og:description", content: "Presidents, governors, party control and the national mood across two centuries." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: PoliticsPage,
});

const partyVar = (party?: string) => party === "Democrat" ? "var(--dem)" : party === "Republican" ? "var(--rep)" : "var(--neutral-map)";

function PoliticsPage() {
  const [pol, setPol] = useState<PoliticalData | null>(null);
  const [el, setEl] = useState<ElectionsData | null>(null);

  useEffect(() => {
    loadPolitical().then(setPol).catch(() => toast.error("Couldn't load the political history"));
    loadElections().then(setEl).catch(() => {});
  }, []);

  const governors = useMemo(() => Object.entries(pol?.governors ?? {}).sort(([a], [b]) => a.localeCompare(b)), [pol]);
  const senators = useMemo(() => Object.entries(pol?.senators ?? {}).sort(([a], [b]) => a.localeCompare(b)), [pol]);

  const longest = useMemo(() => {
    if (!pol) return [];
    return [...pol.all_officeholders]
      .map((o) => ({ ...o, span: o.end_year - o.start_year }))
      .sort((a, b) => b.span - a.span)
      .slice(0, 10);
  }, [pol]);

  const seatStrips = useMemo(() => {
    if (!pol) return { governors: [] as [string, PoliticalData["seat_history"][string]][], senators: [] as [string, PoliticalData["seat_history"][string]][], reps: [] as [string, PoliticalData["seat_history"][string]][] };
    const entries = Object.entries(pol.seat_history).sort(([a], [b]) => a.localeCompare(b));
    return {
      governors: entries.filter(([k]) => k.startsWith("Governor")),
      senators: entries.filter(([k]) => k.startsWith("Senator")),
      reps: entries.filter(([k]) => k.startsWith("Representative")),
    };
  }, [pol]);

  const envs = el?.past_elections ?? [];
  const maxEnv = Math.max(1, ...envs.map((e) => Math.abs(e.environment_strength)));

  return (
    <div className="min-h-screen bg-background">
      <AppNav />
      <main className="mx-auto max-w-6xl px-4 py-6">
        <header className="pb-3">
          <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">Two centuries of power</p>
          <h1 className="font-display text-4xl font-extrabold sm:text-5xl">Political History</h1>
          <p className="mt-1 text-muted-foreground">Who has governed the Republic of Northern California, 2026 to today.</p>
        </header>
        <div className="masthead-rule" />

        {!pol ? (
          <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-32" />)}</div>
        ) : (
          <>
            <section className="mt-6">
              <h2 className="font-display text-2xl font-bold">The Nation's Leaders</h2>
              <div className="mt-3 grid gap-3 sm:grid-cols-2">
                <OfficerCard title="President" o={pol.president} />
                <OfficerCard title="Vice President" o={pol.vice_president} />
              </div>
              <h3 className="mt-6 font-mono text-xs uppercase tracking-widest text-muted-foreground">Governors</h3>
              <div className="mt-2 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                {governors.map(([state, o]) => <OfficerCard key={state} title={state} o={o} />)}
              </div>
              <h3 className="mt-6 font-mono text-xs uppercase tracking-widest text-muted-foreground">Senators</h3>
              <div className="mt-2 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                {senators.map(([seat, o]) => <OfficerCard key={seat} title={seat} o={o} />)}
              </div>
            </section>

            {!!envs.length && (
              <section className="mt-10">
                <h2 className="font-display text-2xl font-bold">The National Mood, 2026–2224</h2>
                <p className="mt-1 text-sm text-muted-foreground">Each bar is one election year — blue means a Democratic-leaning year, red a Republican one; taller means stronger.</p>
                <div className="mt-3 flex h-28 items-end gap-px rounded-sm border bg-card p-2 shadow-sm">
                  {envs.map((e) => {
                    const dem = e.environment.toLowerCase().includes("democratic");
                    return (
                      <div
                        key={e.year}
                        title={`${e.year}: ${e.environment}`}
                        className="flex-1 rounded-sm transition-all duration-200 hover:opacity-70"
                        style={{ height: `${(Math.abs(e.environment_strength) / maxEnv) * 100}%`, background: dem ? "var(--dem)" : "var(--rep)", minHeight: 2 }}
                      />
                    );
                  })}
                </div>
                <div className="mt-1 flex justify-between font-mono text-[10px] text-muted-foreground">
                  <span>{envs[0]?.year}</span><span>{envs[envs.length - 1]?.year}</span>
                </div>
              </section>
            )}

            <section className="mt-10">
              <h2 className="font-display text-2xl font-bold">Seat Control Over Time</h2>
              <p className="mt-1 text-sm text-muted-foreground">Every holder of every seat, left to right, 2026 to today.</p>
              <StripGroup title="Governors" strips={seatStrips.governors} />
              <StripGroup title="Senators" strips={seatStrips.senators} />
              <StripGroup title="Representatives" strips={seatStrips.reps} />
            </section>

            <section className="mt-10">
              <h2 className="font-display text-2xl font-bold">Longest-Serving Officeholders</h2>
              <div className="mt-3 overflow-hidden rounded-sm border bg-card shadow-sm">
                <table className="w-full text-sm">
                  <thead className="bg-muted text-left font-mono text-xs uppercase">
                    <tr><th className="p-2">Name</th><th className="p-2">Seat</th><th className="p-2">Years</th><th className="p-2 text-right">Tenure</th></tr>
                  </thead>
                  <tbody>
                    {longest.map((o, i) => (
                      <tr key={i} className="border-t">
                        <td className="p-2 font-medium">{o.name} <span style={{ color: partyVar(o.party) }}>({o.party?.[0]})</span></td>
                        <td className="p-2 text-muted-foreground">{o.seat_id}</td>
                        <td className="p-2 font-mono text-xs">{o.start_year}–{o.end_year}</td>
                        <td className="p-2 text-right font-mono">{o.span} yrs</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}
      </main>
    </div>
  );
}

function OfficerCard({ title, o }: { title: string; o: PoliticalData["president"] | undefined }) {
  if (!o) return null;
  return (
    <div className="rounded-sm border bg-card p-3 shadow-sm transition-shadow hover:shadow-md">
      <p className="font-mono text-[10px] uppercase tracking-widest text-muted-foreground">{title}</p>
      <p className="mt-0.5 font-display text-lg font-bold leading-tight">{o.name}</p>
      <p className="text-sm" style={{ color: partyVar(o.party) }}>{o.party}</p>
      <p className="mt-1 text-xs text-muted-foreground">
        {o.home_city}, {o.home_state} · first elected {o.first_elected}
        {o.terms ? ` · ${o.terms} term${o.terms > 1 ? "s" : ""}` : ""}
        {o.next_election ? ` · next election ${o.next_election}` : ""}
      </p>
    </div>
  );
}

function StripGroup({ title, strips }: { title: string; strips: [string, PoliticalData["seat_history"][string]][] }) {
  if (!strips.length) return null;
  return (
    <div className="mt-4">
      <h3 className="font-mono text-xs uppercase tracking-widest text-muted-foreground">{title}</h3>
      <div className="mt-2 space-y-1.5">
        {strips.map(([seat, holders]) => {
          const first = holders[0]?.start_year ?? 2026;
          const last = holders[holders.length - 1]?.end_year ?? 2226;
          const span = Math.max(1, last - first);
          return (
            <div key={seat} className="grid grid-cols-[10rem_1fr] items-center gap-2 sm:grid-cols-[16rem_1fr]">
              <span className="truncate text-xs text-muted-foreground">{seat.replace(/ \| /g, " · ")}</span>
              <div className="flex h-3.5 overflow-hidden rounded-sm border bg-card">
                {holders.map((h, i) => (
                  <div
                    key={i}
                    title={`${h.name} (${h.party?.[0]}) ${h.start_year}–${h.end_year}`}
                    style={{ width: `${((h.end_year - h.start_year) / span) * 100}%`, background: partyVar(h.party), minWidth: 2 }}
                    className="h-full transition-opacity hover:opacity-70"
                  />
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
