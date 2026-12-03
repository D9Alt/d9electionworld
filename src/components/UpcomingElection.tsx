import { PrimaryControls } from "@/components/PrimaryControls";
import { PollSources } from "@/components/PollSources";
import { useMemo, useState } from "react";
import { Input } from "@/components/ui/input";
import { Slider } from "@/components/ui/slider";
import { SectionTabs } from "@/components/SectionTabs";
import { OFFICES, type Office } from "@/lib/elections";
import type { CandidateScandal, ScandalSettings, UpcomingMatchup } from "@/lib/pyodide-sim";
import { displayCityName, displayPersonName, displaySeatLabel } from "@/lib/display-names";
import { pollPrediction } from "@/lib/predictions";
import { DemographicDetails } from "@/components/DemographicDetails";
import { Coins } from "lucide-react";

export function UpcomingElection({ rows, scandals, onChange, year, updating, disabled }: {
  rows: UpcomingMatchup[]; scandals: ScandalSettings; year: number; updating: boolean; disabled: boolean;
  onChange: (seatId: string, party: string, scandal: CandidateScandal) => void;
}) {
  const [office, setOffice] = useState<Office>("Representative");
  const [selected, setSelected] = useState("");
  const [query, setQuery] = useState("");
  const shown = useMemo(() => rows.filter((row) => row.office === office && `${row.seat} ${displaySeatLabel(row.seat)} ${row.candidates.map((c) => `${c.name} ${displayPersonName(c.name)}`).join(" ")}`.toLowerCase().includes(query.toLowerCase())), [rows, office, query]);
  const race = shown.find((row) => row.seatId === selected) ?? shown[0];
  const prediction = race ? pollPrediction(race.poll.democratic_percent, race.poll.republican_percent) : null;
  return <section className="border-b py-5">
    <div className="mb-4 flex flex-wrap items-end justify-between gap-2"><h2 className="font-display text-2xl font-bold">Upcoming matchups · {year}</h2><span role="status" className="text-xs text-muted-foreground">{updating ? "Updating polls…" : `${rows.length} races · simulated polling · 95% confidence`}</span></div>
    <SectionTabs items={OFFICES.map((value) => ({ value, label: value }))} value={office} onChange={(value) => { setOffice(value); setSelected(""); }}/>
    <div className="mt-4 grid min-w-0 gap-5 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.4fr)]">
      <div className="min-w-0"><Input aria-label="Search upcoming matchups" placeholder="Search seats or candidates…" value={query} onChange={(e) => setQuery(e.target.value)}/><div className="mt-3 max-h-96 overflow-auto"><table className="w-full min-w-[520px] text-left text-xs"><thead className="sticky top-0 bg-background"><tr><th className="py-2">Seat</th><th className="px-2 py-2 text-right text-dem">D</th><th className="px-2 py-2 text-right text-rep">R</th><th className="px-2 py-2 text-right">Undecided</th><th className="px-2 py-2">Prediction</th><th className="py-2 text-right">MOE</th></tr></thead><tbody>{shown.map((row) => {
        const forecast = pollPrediction(row.poll.democratic_percent, row.poll.republican_percent);
        return <tr key={row.seatId} className={row.seatId === race?.seatId ? "bg-muted" : ""}><td className="border-t py-2"><Input type="radio" className="mr-2 inline-block h-3 w-3 accent-primary" aria-label={`Edit campaign for ${row.seatId}`} name="upcoming-race" checked={row.seatId === race?.seatId} onChange={() => setSelected(row.seatId)}/><span>{displaySeatLabel(row.seat)}</span></td><td className="border-t px-2 py-2 text-right font-mono text-dem">{row.poll.democratic_percent.toFixed(1)}%</td><td className="border-t px-2 py-2 text-right font-mono text-rep">{row.poll.republican_percent.toFixed(1)}%</td><td className="border-t px-2 py-2 text-right font-mono text-muted-foreground">{row.poll.undecided_percent.toFixed(1)}%</td><td className={`border-t px-2 py-2 font-semibold ${forecast.party === "Democrat" ? "text-dem" : forecast.party === "Republican" ? "text-rep" : "text-muted-foreground"}`}>{forecast.label}{forecast.party ? ` ${forecast.party[0]}` : ""}</td><td className="border-t py-2 text-right font-mono">±{row.poll.margin_of_error.toFixed(1)}</td></tr>;
      })}</tbody></table>{!shown.length && <p className="py-8 text-sm text-muted-foreground">No upcoming races.</p>}</div></div>
      {race && <div className="min-w-0"><div className="mb-3 flex flex-wrap justify-between gap-2"><h3 className="font-semibold">{displaySeatLabel(race.seat)} · {prediction?.label}{prediction?.party ? ` ${prediction.party[0]}` : ""}</h3><span className="font-mono text-xs text-muted-foreground">Simulated poll · n={race.poll.sample_size} · ±{race.poll.margin_of_error.toFixed(1)} pp</span></div><p className="mb-3 font-mono text-xs text-muted-foreground">Undecided {race.poll.undecided_percent.toFixed(1)}%</p><div className="grid gap-5 sm:grid-cols-2">{race.candidates.map((candidate) => {
        const scandal = scandals[race.seatId]?.[candidate.party] ?? { severity: 0, description: "" };
        const primary = race.primaries[candidate.party];
        const support = candidate.party === "Democrat" ? race.poll.democratic_percent : race.poll.republican_percent;
        return <div key={candidate.party} className="min-w-0 border-t pt-3">{primary && <PrimaryControls party={candidate.party} view={primary} campaign={scandal} disabled={disabled || race.primary_done} onChange={(value) => onChange(race.seatId, candidate.party, value)}/>}<p className={candidate.party === "Democrat" ? "text-xs font-semibold text-dem" : "text-xs font-semibold text-rep"}>{candidate.party} · {candidate.isIncumbent ? "Incumbent" : "Challenger"}</p><p title={candidate.name} className="mt-1 break-words text-lg font-semibold">{displayPersonName(candidate.name)}</p><p className="mt-1 text-xs text-muted-foreground">Quality {candidate.quality} · {displayCityName(candidate.home_city)} · {candidate.culture ?? "Standard"}</p><DemographicDetails person={candidate} compact/><p className="mt-3 font-mono text-sm">Polling {support.toFixed(1)}% <span className="text-xs text-muted-foreground">({Math.max(0, support-race.poll.margin_of_error).toFixed(1)}–{Math.min(100, support+race.poll.margin_of_error).toFixed(1)}%)</span></p><label className="mt-4 mb-2 flex items-center gap-2 text-xs" htmlFor={`fundraising-${candidate.party}`}><Coins className="size-3.5"/>Funds raised · USD</label><Input id={`fundraising-${candidate.party}`} aria-label={`${candidate.party} fundraising`} type="number" inputMode="decimal" min={0} max={1000000000} step={1000} disabled={disabled} value={scandal.fundraising ?? 0} onChange={(e) => { const amount = Number(e.target.value); if (Number.isFinite(amount)) onChange(race.seatId, candidate.party, { ...scandal, fundraising: Math.min(1000000000, Math.max(0, amount)) }); }}/><div className="mt-5 flex justify-between text-xs"><label>Scandal severity</label><output className="font-mono">{scandal.severity}/100</output></div><Slider aria-label={`${candidate.party} scandal severity`} className="my-4" min={0} max={100} step={1} disabled={disabled} value={[scandal.severity]} onValueChange={(values) => onChange(race.seatId, candidate.party, { ...scandal, severity: values[0] ?? 0 })}/><Input aria-label={`${candidate.party} scandal description`} placeholder="Scandal description" maxLength={240} disabled={disabled} value={scandal.description} onChange={(e) => onChange(race.seatId, candidate.party, { ...scandal, description: e.target.value })}/></div>;
      })}</div><PollSources rows={race.poll_sources}/></div>}
    </div>
  </section>;
}