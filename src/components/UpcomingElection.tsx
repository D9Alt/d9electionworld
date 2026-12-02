import { useMemo, useState } from "react";
import { Input } from "@/components/ui/input";
import { Slider } from "@/components/ui/slider";
import { SectionTabs } from "@/components/SectionTabs";
import { OFFICES, type Office } from "@/lib/elections";
import type { CandidateScandal, ScandalSettings, UpcomingMatchup } from "@/lib/pyodide-sim";

export function UpcomingElection({ rows, scandals, onChange, year, updating, disabled }: {
  rows: UpcomingMatchup[]; scandals: ScandalSettings; year: number; updating: boolean; disabled: boolean;
  onChange: (seatId: string, party: string, scandal: CandidateScandal) => void;
}) {
  const [office, setOffice] = useState<Office>("Representative");
  const [selected, setSelected] = useState("");
  const [query, setQuery] = useState("");
  const shown = useMemo(() => rows.filter((row) => row.office === office && `${row.seat} ${row.candidates.map((c) => c.name).join(" ")}`.toLowerCase().includes(query.toLowerCase())), [rows, office, query]);
  const race = shown.find((row) => row.seatId === selected) ?? shown[0];
  return <section className="border-b py-5">
    <div className="mb-4 flex flex-wrap items-end justify-between gap-2"><h2 className="font-display text-2xl font-bold">Upcoming matchups · {year}</h2><span role="status" className="text-xs text-muted-foreground">{updating ? "Updating polls…" : `${rows.length} races · simulated polling · 95% confidence`}</span></div>
    <SectionTabs items={OFFICES.map((value) => ({ value, label: value }))} value={office} onChange={(value) => { setOffice(value); setSelected(""); }}/>
    <div className="mt-4 grid min-w-0 gap-5 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.4fr)]">
      <div className="min-w-0"><Input aria-label="Search upcoming matchups" placeholder="Search seats or candidates…" value={query} onChange={(e) => setQuery(e.target.value)}/><div className="mt-3 max-h-96 overflow-auto"><table className="w-full text-left text-xs"><thead className="sticky top-0 bg-background"><tr><th className="py-2">Seat</th><th className="py-2 text-right text-dem">D</th><th className="py-2 text-right text-rep">R</th><th className="py-2 text-right">MOE</th></tr></thead><tbody>{shown.map((row) => <tr key={row.seatId} className={row.seatId === race?.seatId ? "bg-muted" : ""}><td className="border-t py-2"><Input type="radio" className="mr-2 inline-block h-3 w-3 accent-primary" aria-label={`Edit scandals for ${row.seatId}`} name="upcoming-race" checked={row.seatId === race?.seatId} onChange={() => setSelected(row.seatId)}/><span>{row.seat}</span></td><td className="border-t py-2 text-right font-mono text-dem">{row.poll.democratic_percent.toFixed(1)}%</td><td className="border-t py-2 text-right font-mono text-rep">{row.poll.republican_percent.toFixed(1)}%</td><td className="border-t py-2 text-right font-mono">±{row.poll.margin_of_error.toFixed(1)}</td></tr>)}</tbody></table>{!shown.length && <p className="py-8 text-sm text-muted-foreground">No upcoming races.</p>}</div></div>
      {race && <div className="min-w-0"><div className="mb-3 flex flex-wrap justify-between gap-2"><h3 className="font-semibold">{race.seat}</h3><span className="font-mono text-xs text-muted-foreground">Simulated poll · n={race.poll.sample_size} · ±{race.poll.margin_of_error.toFixed(1)} pp</span></div><div className="grid gap-5 sm:grid-cols-2">{race.candidates.map((candidate) => {
        const scandal = scandals[race.seatId]?.[candidate.party] ?? { severity: 0, description: "" };
        const support = candidate.party === "Democrat" ? race.poll.democratic_percent : race.poll.republican_percent;
        return <div key={candidate.party} className="min-w-0 border-t pt-3"><p className={candidate.party === "Democrat" ? "text-xs font-semibold text-dem" : "text-xs font-semibold text-rep"}>{candidate.party} · {candidate.isIncumbent ? "Incumbent" : "Challenger"}</p><p className="mt-1 break-words text-lg font-semibold">{candidate.name}</p><p className="mt-1 text-xs text-muted-foreground">Quality {candidate.quality} · {candidate.home_city} · {candidate.culture ?? "Standard"}</p><p className="mt-3 font-mono text-sm">Polling {support.toFixed(1)}% <span className="text-xs text-muted-foreground">({Math.max(0, support-race.poll.margin_of_error).toFixed(1)}–{Math.min(100, support+race.poll.margin_of_error).toFixed(1)}%)</span></p><div className="mt-5 flex justify-between text-xs"><label>Scandal severity</label><output className="font-mono">{scandal.severity}/100</output></div><Slider aria-label={`${candidate.party} scandal severity`} className="my-4" min={0} max={100} step={1} disabled={disabled} value={[scandal.severity]} onValueChange={(values) => onChange(race.seatId, candidate.party, { ...scandal, severity: values[0] ?? 0 })}/><Input aria-label={`${candidate.party} scandal description`} placeholder="Scandal description" maxLength={240} disabled={disabled} value={scandal.description} onChange={(e) => onChange(race.seatId, candidate.party, { ...scandal, description: e.target.value })}/></div>;
      })}</div></div>}
    </div>
  </section>;
}