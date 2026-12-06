import { DemographicDetails } from "@/components/DemographicDetails";
import { displayCityName, displayPersonName, displaySeatLabel } from "@/lib/display-names";
import { createFileRoute } from "@tanstack/react-router";
import { useDeferredValue, useMemo, useState } from "react";
import { AppNav } from "@/components/AppNav";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { PersonHistory } from "@/components/PersonHistory";
import { RecordFields } from "@/components/RecordFields";
import { useRecords } from "@/lib/use-records";
import type { CurrentOfficer } from "@/lib/data";
import { useWorld } from "@/lib/world";

export const Route = createFileRoute("/politics")({
  head: () => ({ meta: [
    { title: "Complete Political History — Election World" },
    { name: "description", content: "Every world’s politicians, election appearances and recorded office tenures, from 2026 onward." },
    { property: "og:title", content: "Election World — Complete Political Record" },
    { property: "og:description", content: "The complete, evolving record of politicians, election results and office tenures." },
    { property: "og:type", content: "website" }, { name: "twitter:card", content: "summary_large_image" },
  ] }), component: PoliticsPage,
});
const partyClass = (party?: string) => party === "Democrat" ? "text-dem" : party === "Republican" ? "text-rep" : "text-muted-foreground";

function PoliticsPage() {
  const { worldDef } = useWorld();
  const { records, political, elections, year, loading, error } = useRecords();
  const [query, setQuery] = useState("");
  const q = useDeferredValue(query.toLowerCase().trim());
  const [party, setParty] = useState("all");
  const [office, setOffice] = useState("all");
  const [page, setPage] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  const [view, setView] = useState("directory");
  const all = useMemo(() => Object.values(records ?? {}), [records]);
  const filtered = useMemo(() => all.filter((r) => (!q || `${r.person.name} ${displayPersonName(r.person.name)} ${r.person.home_city ?? ""} ${displayCityName(r.person.home_city)} ${r.person.home_state ?? ""}`.toLowerCase().includes(q)) && (party === "all" || r.person.party === party) && (office === "all" || r.tenures.some((t) => t.seatId.startsWith(office + " |")) || r.elections.some((e) => e.race.office === office))).sort((a, b) => a.person.name.localeCompare(b.person.name)), [all, q, party, office]);
  const totals = useMemo(() => ({ appearances: all.reduce((n, r) => n + r.elections.length, 0), tenures: all.reduce((n, r) => n + r.tenures.length, 0) }), [all]);
  const selectedRecord = selected ? records?.[selected] : null;
  const seats = Object.entries(political?.seat_history ?? {}).sort(([a], [b]) => a.localeCompare(b));
  const leaders: [string, CurrentOfficer][] = political ? [
    ["President", political.president], ["Vice President", political.vice_president],
    ...(political.attorney_general ? [["Attorney General", political.attorney_general] as [string, CurrentOfficer]] : []),
    ...Object.entries(political.governors).map(([s, o]) => [`Governor · ${s}`, o] as [string, CurrentOfficer]),
    ...Object.entries(political.senators).map(([s, o]) => [`Senator · ${s}`, o] as [string, CurrentOfficer]),
    ...Object.entries(political.representatives).map(([s, o]) => [`Representative · ${s}`, o] as [string, CurrentOfficer]),
  ] : [];
  return <div className="min-h-screen bg-background"><AppNav /><main className="mx-auto max-w-6xl px-4 py-6">
    <header className="pb-5"><p className="font-mono text-xs uppercase text-muted-foreground">{worldDef.name} · {year}</p><h1 className="mt-2 font-display text-4xl font-extrabold sm:text-5xl">Political History</h1></header><div className="masthead-rule" />
    <div className="grid grid-cols-3 gap-4 border-b py-5"><Stat label="Politicians" value={all.length} /><Stat label="Election appearances" value={totals.appearances} /><Stat label="Recorded tenures" value={totals.tenures} /></div>
    <nav className="my-5 flex flex-wrap gap-2">{([["directory", "Politicians"], ["leaders", "Current officeholders"], ["seats", "Seat history"], ["environment", "Election environments"]] as const).map(([v, label]) => <Button key={v} variant={view === v ? "default" : "outline"} size="sm" onClick={() => setView(v)}>{label}</Button>)}</nav>
    {error && <p role="alert">Couldn't load the records. Please reload.</p>}
    {loading ? <Skeleton className="h-96" /> : <>
      {view === "directory" && <>
        <div className="flex flex-wrap gap-2"><Input aria-label="Search politicians" placeholder="Search name, city or state…" className="w-full sm:w-72" value={query} onChange={(e) => { setQuery(e.target.value); setPage(0); }} />
          <Select value={party} onValueChange={(v) => { setParty(v); setPage(0); }}><SelectTrigger className="w-40" aria-label="Party filter"><SelectValue /></SelectTrigger><SelectContent>{["all", "Democrat", "Republican"].map((v) => <SelectItem key={v} value={v}>{v === "all" ? "All parties" : v}</SelectItem>)}</SelectContent></Select>
          <Select value={office} onValueChange={(v) => { setOffice(v); setPage(0); }}><SelectTrigger className="w-44" aria-label="Office filter"><SelectValue /></SelectTrigger><SelectContent>{["all", "President", "Vice President", "Attorney General", "Governor", "Senator", "Representative"].map((v) => <SelectItem key={v} value={v}>{v === "all" ? "All offices" : v}</SelectItem>)}</SelectContent></Select>
        </div>
        <div className="mt-5 grid items-start gap-8 lg:grid-cols-[1fr_1fr]">
          <div className="min-w-0"><p className="mb-2 font-mono text-xs text-muted-foreground">{filtered.length.toLocaleString()} politicians</p>
            {filtered.slice(page * 40, page * 40 + 40).map((r) => <Button key={r.person.name} variant="ghost" onClick={() => setSelected(r.person.name)} className={`h-auto min-h-16 w-full justify-between gap-3 whitespace-normal rounded-none border-b px-2 text-left ${selected === r.person.name ? "bg-secondary" : ""}`}><span className="min-w-0"><span className="block font-semibold" title={r.person.name}>{displayPersonName(r.person.name)}</span><span className={`text-xs ${partyClass(r.person.party)}`}>{r.person.party ?? "Unrecorded"} · {displayCityName(r.person.home_city)}</span></span><span className="shrink-0 text-right font-mono text-xs text-muted-foreground">{r.elections.length} elections<br />{r.tenures.length} tenures</span></Button>)}
            {!filtered.length && <p className="py-10 text-muted-foreground">No matching politicians.</p>}
            <div className="mt-3 flex items-center justify-between"><Button variant="outline" size="sm" disabled={!page} onClick={() => setPage((p) => p - 1)}>Previous</Button><span className="font-mono text-xs">{page + 1} / {Math.max(1, Math.ceil(filtered.length / 40))}</span><Button variant="outline" size="sm" disabled={(page + 1) * 40 >= filtered.length} onClick={() => setPage((p) => p + 1)}>Next</Button></div>
          </div>
          <section className="min-w-0 lg:sticky lg:top-24 lg:max-h-[80vh] lg:overflow-auto">{selectedRecord ? <><p className={`text-sm ${partyClass(selectedRecord.person.party)}`}>{selectedRecord.person.party} · {selectedRecord.person.career_status ?? "Status unrecorded"}</p><h2 className="mt-1 font-display text-3xl font-bold">{displayPersonName(selectedRecord.person.name)}</h2><p className="mt-2 text-sm text-muted-foreground">Born {selectedRecord.person.birth_year ?? "—"}{selectedRecord.person.death_year ? ` · Died ${selectedRecord.person.death_year}` : ""} · {displayCityName(selectedRecord.person.home_city)}, {displayCityName(selectedRecord.person.home_state)}</p><DemographicDetails person={selectedRecord.person}/><Button asChild variant="outline" size="sm" className="mt-3"><a href={`/lookup?person=${encodeURIComponent(selectedRecord.person.name)}`}>Residence & biography</a></Button><PersonHistory key={selectedRecord.person.name} record={selectedRecord} year={year} /><details className="mt-6 border-t pt-3"><summary className="cursor-pointer text-sm font-medium">Complete politician record</summary><RecordFields value={selectedRecord.person} /></details></> : <div className="border-t py-10 text-muted-foreground">Political register · 2026–{year}<p className="mt-2 font-display text-2xl text-foreground">{all.length.toLocaleString()} lives in public service</p></div>}</section>
        </div>
      </>}
      {view === "leaders" && <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{leaders.filter(([, o]) => o?.name).map(([seat, o]) => <Button key={seat} variant="outline" className="h-auto min-h-28 flex-col items-start whitespace-normal p-4 text-left" onClick={() => { setSelected(o.name); setView("directory"); }}><span className="text-xs text-muted-foreground">{seat}</span><span className="mt-1 font-display text-xl" title={o.name}>{displayPersonName(o.name)}</span><span className={`text-xs ${partyClass(o.party)}`}>{o.party} · first elected {o.first_elected ?? "—"} · next {o.next_election ?? "—"}</span></Button>)}</div>}
      {view === "seats" && <div>{seats.map(([seat, holders]) => <details key={seat} className="border-b py-4"><summary className="cursor-pointer font-medium">{displaySeatLabel(seat)}<span className="ml-3 font-mono text-xs text-muted-foreground">{holders.length} tenures</span></summary><div className="mt-3">{holders.map((h, i) => <Button key={i} variant="ghost" className="h-auto w-full justify-between gap-3 whitespace-normal border-b py-3 text-left" onClick={() => { setSelected(h.name); setView("directory"); }}><span title={h.name}>{displayPersonName(h.name)}<span className={`ml-2 text-xs ${partyClass(h.party)}`}>{h.party}</span></span><span className="shrink-0 font-mono text-xs">{h.start_year}–{h.end_year ?? "Present"}</span></Button>)}</div></details>)}</div>}
      {view === "environment" && <div className="space-y-2">{[...(elections?.past_elections ?? [])].reverse().map((e) => <details key={e.year} className="border-b py-3"><summary className="cursor-pointer text-sm"><span className="mr-3 font-mono">{e.year}</span>{e.environment}<span className="ml-3 text-muted-foreground">{e.environment_strength}</span></summary><RecordFields value={e} /></details>)}</div>}
    </>}
  </main></div>;
}
function Stat({ label, value }: { label: string; value: number }) { return <div><p className="font-mono text-xl font-semibold sm:text-3xl">{value.toLocaleString()}</p><p className="mt-1 text-xs text-muted-foreground sm:text-sm">{label}</p></div>; }
