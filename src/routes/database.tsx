import { PrimaryResults } from "@/components/PrimaryResults";
import { displayCityName, displayPersonName, displaySeatLabel } from "@/lib/display-names";
import { createFileRoute } from "@tanstack/react-router";
import { useDeferredValue, useEffect, useMemo, useState } from "react";
import { AppNav } from "@/components/AppNav";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { loadCities, type CityStats, type Officeholder } from "@/lib/data";
import { OFFICES, rating, RATING_VAR, popularVoteTotal, candidateVotes, voteCountLabel, type Office, type RaceRecord } from "@/lib/elections";
import { useRecords } from "@/lib/use-records";
import { useWorld } from "@/lib/world";
import { VotingReferences } from "@/components/VotingReferences";

export const Route = createFileRoute("/database")({
  head: () => ({
    meta: [
      { title: "World Database — Election World" },
      { name: "description", content: "Browse every world’s officeholders, elections and cities, with population, partisan lean and complete results." },
      { property: "og:title", content: "Election World — World Database" },
      { property: "og:description", content: "Every officeholder, election and city, with population and full candidate results." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: DatabasePage,
});

type Tab = "officeholders" | "elections" | "cities";
const PAGE = 50;

function partyClass(p?: string | null) {
  return p === "Democrat" ? "text-dem" : p === "Republican" ? "text-rep" : "text-muted-foreground";
}

function DatabasePage() {
  const { records, elections, political, loading, year } = useRecords();
  const { world, worldDef } = useWorld();
  const [tab, setTab] = useState<Tab>("officeholders");
  const [q, setQ] = useState("");
  const [office, setOffice] = useState<string>("all");
  const [raceYear, setRaceYear] = useState<string>("all");
  const [page, setPage] = useState(0);
  const [seedCities, setSeedCities] = useState<Record<string, CityStats> | null>(null);

  useEffect(() => { let live = true; setSeedCities(null); loadCities(worldDef).then((c) => live && setSeedCities(c)).catch(() => live && setSeedCities({})); return () => { live = false; }; }, [worldDef.id]);
  useEffect(() => { setPage(0); }, [q, office, raceYear, tab]);

  const query = useDeferredValue(q.trim().toLowerCase());

  // City stats: live world wins, otherwise the compact seed asset.
  const cities = useMemo<CityStats[]>(() => {
    if (world?.["city_registration"]) {
      const registration = world["city_registration"] as Record<string, Record<string, CityStats>>;
      return Object.entries(registration).flatMap(([state, entries]) => Object.entries(entries).map(([city, values]) => ({
        ...values, city, state, pvi: worldDef.id !== "norcal" ? 100 - (world.city_pvi[city] ?? 50) : world.city_pvi[city] ?? 50,
      })));
    }
    if (world?.property_registry) {
      const pvi = world.city_pvi ?? {};
      return Object.values(world.property_registry.cities).map((c) => ({
        city: c.city, state: c.state, population: c.population,
        is_state_capital: c.is_state_capital, is_federal_capital_district: c.is_federal_capital_district,
        pvi: pvi[c.city] === undefined ? undefined : worldDef.pviParty === "Republican" ? 100 - (pvi[c.city] ?? 50) : pvi[c.city],
      }));
    }
    return seedCities ? Object.values(seedCities) : [];
  }, [world, seedCities, worldDef]);

  const officeholders = useMemo<Officeholder[]>(() => {
    const all: Officeholder[] = records ? Object.values(records).flatMap((record) => record.tenures.map((tenure) => ({
      ...tenure, office: tenure.seatId.split(" | ")[0] ?? "", seat: tenure.seatId.split(" | ").slice(1).join(" | "),
      seat_id: tenure.seatId,
      ...(record.person.home_city ? { home_city: record.person.home_city } : {}),
    }))) : [];
    return [...all].sort((a, b) => b.start_year - a.start_year || a.seat.localeCompare(b.seat));
  }, [records]);

  const allRaces = useMemo(() => {
    const hist = world?.election_history ?? elections?.election_history ?? {};
    const out: (RaceRecord & { seatId: string; rating: string })[] = [];
    for (const [seatId, races] of Object.entries(hist)) {
      for (const r of races) out.push({ ...r, seatId, rating: rating(r.winner_party, r.margin) });
    }
    return out.sort((a, b) => b.year - a.year || a.seatId.localeCompare(b.seatId));
  }, [world, elections]);

  const raceYears = useMemo(() => [...new Set(allRaces.map((r) => r.year))].sort((a, b) => b - a), [allRaces]);

  const filteredOfficeholders = useMemo(() => officeholders.filter((o) =>
    (office === "all" || o.office === office) &&
    (!query || `${o.name} ${displayPersonName(o.name)} ${o.seat} ${o.party} ${o.home_city}`.toLowerCase().includes(query)),
  ), [officeholders, office, query]);

  const filteredRaces = useMemo(() => allRaces.filter((r) =>
    (office === "all" || r.office === office) &&
    (raceYear === "all" || r.year === Number(raceYear)) &&
    (!query || `${r.seat} ${r.winner} ${displayPersonName(r.winner)} ${r.candidates.map((c) => c?.name).join(" ")}`.toLowerCase().includes(query)),
  ), [allRaces, office, raceYear, query]);

  const filteredCities = useMemo(() => cities
    .filter((c) => !query || `${c.city} ${c.state}`.toLowerCase().includes(query))
    .sort((a, b) => (b.population ?? 0) - (a.population ?? 0)), [cities, query]);

  const totalPop = useMemo(() => cities.reduce((s, c) => s + (c.population ?? 0), 0), [cities]);

  const shown = tab === "officeholders" ? filteredOfficeholders.length : tab === "elections" ? filteredRaces.length : filteredCities.length;
  const pages = Math.max(1, Math.ceil(shown / PAGE));

  return (
    <div className="min-h-screen bg-background">
      <AppNav />
      <main className="mx-auto max-w-6xl px-4 py-6">
        <header className="pb-3">
          <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">Republic archives</p>
          <h1 className="font-display text-4xl font-extrabold sm:text-5xl">World Database</h1>
          <p className="mt-1 text-muted-foreground">
            As of {year} · {officeholders.length.toLocaleString()} officeholders · {allRaces.length.toLocaleString()} elections · {cities.length} cities · {totalPop.toLocaleString()} people
          </p>
        </header>
        <div className="masthead-rule" />
        {worldDef.id !== "norcal" && <VotingReferences/>}

        <div className="mt-4 flex flex-wrap items-center gap-2">
          <Button size="sm" variant={tab === "officeholders" ? "default" : "outline"} onClick={() => setTab("officeholders")}>Officeholders</Button>
          <Button size="sm" variant={tab === "elections" ? "default" : "outline"} onClick={() => setTab("elections")}>Elections</Button>
          <Button size="sm" variant={tab === "cities" ? "default" : "outline"} onClick={() => setTab("cities")}>Cities</Button>
          <Input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder={tab === "cities" ? "Search a city or state…" : tab === "elections" ? "Search a seat or candidate…" : "Search a name, seat or city…"}
            className="w-64"
          />
          {tab !== "cities" && (
            <Select value={office} onValueChange={setOffice}>
              <SelectTrigger className="w-44"><SelectValue placeholder="All offices" /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All offices</SelectItem>
                {OFFICES.map((o: Office) => <SelectItem key={o} value={o}>{o}</SelectItem>)}
              </SelectContent>
            </Select>
          )}
          {tab === "elections" && (
            <Select value={raceYear} onValueChange={setRaceYear}>
              <SelectTrigger className="w-36"><SelectValue placeholder="All years" /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All years</SelectItem>
                {raceYears.map((y) => <SelectItem key={y} value={String(y)}>{y}</SelectItem>)}
              </SelectContent>
            </Select>
          )}
        </div>

        {loading || !records ? (
          <div className="mt-6 space-y-2"><Skeleton className="h-10" /><Skeleton className="h-64" /></div>
        ) : (
          <div className="mt-5 overflow-x-auto rounded-sm border bg-card shadow-sm">
            {tab === "officeholders" && (
              <table className="w-full text-sm">
                <thead className="bg-muted text-left font-mono text-xs uppercase">
                  <tr><th className="p-2">Name</th><th className="p-2">Office</th><th className="p-2">Seat</th><th className="p-2">Party</th><th className="p-2 text-right">Tenure</th><th className="p-2">Home</th></tr>
                </thead>
                <tbody>
                  {filteredOfficeholders.slice(page * PAGE, (page + 1) * PAGE).map((o, i) => (
                    <tr key={`${o.seat_id}:${o.name}:${o.start_year}:${i}`} className="border-t transition-colors hover:bg-muted/50">
                      <td className="p-2"><a className="font-medium hover:underline" href={`/lookup?person=${encodeURIComponent(o.name)}`} title={o.name}>{displayPersonName(o.name)}</a></td>
                      <td className="p-2 text-muted-foreground">{o.office}</td>
                      <td className="p-2">{displaySeatLabel(o.seat)}</td>
                      <td className={`p-2 ${partyClass(o.party)}`}>{o.party}</td>
                      <td className="p-2 text-right font-mono">{o.start_year}–{o.end_year ?? "present"}</td>
                      <td className="p-2 text-muted-foreground">{displayCityName(o.home_city)}</td>
                    </tr>
                  ))}
                  {!filteredOfficeholders.length && <tr><td colSpan={6} className="p-4 text-center text-muted-foreground">No matches.</td></tr>}
                </tbody>
              </table>
            )}

            {tab === "elections" && (
              <table className="w-full text-sm">
                <thead className="bg-muted text-left font-mono text-xs uppercase">
                  <tr><th className="p-2">Year</th><th className="p-2">Race</th><th className="p-2">Winner</th><th className="p-2 text-right">Margin</th><th className="p-2 text-right">Results</th></tr>
                </thead>
                <tbody>
                  {filteredRaces.slice(page * PAGE, (page + 1) * PAGE).map((r, i) => (
                    <tr key={`${r.seatId}:${r.year}:${i}`} className="border-t transition-colors hover:bg-muted/50">
                      <td className="p-2 font-mono">{r.year}</td>
                      <td className="p-2">
                        <span className="mr-2 inline-block h-2.5 w-2.5" style={{ background: RATING_VAR[r.rating] }} />
                        {displaySeatLabel(r.seatId)}
                        {r.election_type && r.election_type !== "Regular" && <span className="ml-1 font-mono text-[10px] text-muted-foreground">{r.election_type}</span>}
                      </td>
                      <td className="p-2">
                        <a className="font-medium hover:underline" href={`/lookup?person=${encodeURIComponent(r.winner ?? "")}`}>{displayPersonName(r.winner)}</a>{" "}
                        <span className={partyClass(r.winner_party)}>({r.winner_party?.[0] ?? "?"})</span>
                      </td>
                      <td className="p-2 text-right font-mono">{r.margin.toFixed(1)}%</td>
                      <td className="p-2 text-right font-mono text-xs text-muted-foreground">
                        {[...r.candidates].filter((c) => c !== null).sort((a, b) => (b.percent ?? 0) - (a.percent ?? 0))
                          .map((c) => `${displayPersonName(c.name).split(" ").pop()} ${c.percent?.toFixed(1) ?? "—"}% · ${voteCountLabel(candidateVotes(r, c))}`).join(" · ")}
                        <span className="mt-1 block">Popular vote: {voteCountLabel(popularVoteTotal(r))}</span><PrimaryResults results={r.primary_results}/>
                      </td>
                    </tr>
                  ))}
                  {!filteredRaces.length && <tr><td colSpan={5} className="p-4 text-center text-muted-foreground">No matches.</td></tr>}
                </tbody>
              </table>
            )}

            {tab === "cities" && (
              <table className="w-full text-sm">
                <thead className="bg-muted text-left font-mono text-xs uppercase">
                  <tr><th className="p-2">City</th><th className="p-2">State / region</th><th className="p-2 text-right">Population</th><th className="p-2 text-right">{worldDef.id !== "norcal" ? "Modeled electorate" : "Households"}</th><th className="p-2 w-56">{worldDef.id !== "norcal" ? "Estimated affiliation" : "Modeled partisan lean"}</th></tr>
                </thead>
                <tbody>
                  {filteredCities.slice(page * PAGE, (page + 1) * PAGE).map((c) => {
                    const dem = c.pvi ?? 50;
                    const rep = 100 - dem;
                    const affiliation = worldDef.id !== "norcal" && c.registered_voters !== undefined;
                    const total = c.registered_voters ?? 0;
                    const registrationD = total ? 100 * (c.registered_democrats ?? 0) / total : 0;
                    const registrationR = total ? 100 * (c.registered_republicans ?? 0) / total : 0;
                    const registrationOther = total ? 100 * (c.independents ?? 0) / total : 0;
                    return (
                      <tr key={c.city} className="border-t transition-colors hover:bg-muted/50">
                        <td className="p-2 font-medium">
                          {displayCityName(c.city)}
                          {c.is_state_capital && <span className="ml-2 rounded-sm bg-accent px-1 font-mono text-[10px] font-semibold">CAPITAL</span>}
                          {c.is_federal_capital_district && <span className="ml-2 rounded-sm bg-accent px-1 font-mono text-[10px] font-semibold">FEDERAL DISTRICT</span>}
                        </td>
                        <td className="p-2 text-muted-foreground">{c.state}{worldDef.id === "pennsylvania" && c.state === "Amish Autonomous Region" && <span className="mt-1 block text-xs">Governor · House · no Senate</span>}</td>
                        <td className="p-2 text-right font-mono">{c.population?.toLocaleString() ?? "—"}</td>
                        <td className="p-2 text-right font-mono">{worldDef.id !== "norcal" ? c.registered_voters?.toLocaleString() ?? "—" : c.households?.toLocaleString() ?? "—"}</td>
                        <td className="p-2">
                          <div className="flex h-3 overflow-hidden rounded-full bg-muted" title={affiliation ? `D ${registrationD.toFixed(1)}% · R ${registrationR.toFixed(1)}% · Other ${registrationOther.toFixed(1)}%` : `Dem ${dem.toFixed(1)}% · Rep ${rep.toFixed(1)}%`}>
                            <div className="h-full bg-dem" style={{ width: `${affiliation ? registrationD : dem}%` }} />
                            <div className="h-full bg-rep" style={{ width: `${affiliation ? registrationR : rep}%` }} />
                            {affiliation && <div className="h-full bg-muted-foreground" style={{ width: `${registrationOther}%` }} />}
                          </div>
                          <p className="mt-1 font-mono text-[10px] text-muted-foreground">{affiliation ? `D ${registrationD.toFixed(1)}% · R ${registrationR.toFixed(1)}% · Other ${registrationOther.toFixed(1)}%` : `D ${dem.toFixed(1)}% · R ${rep.toFixed(1)}%`}</p>
                          {c.independents !== undefined && <p className="mt-1 font-mono text-[10px] text-muted-foreground">Modeled: D {c.registered_democrats} · R {c.registered_republicans} · {affiliation ? "Other" : "I"} {c.independents}</p>}
                          {affiliation && <p className="mt-1 font-mono text-[10px] text-muted-foreground">Voting lean: D {dem.toFixed(1)}% · R {rep.toFixed(1)}%</p>}
                        </td>
                      </tr>
                    );
                  })}
                  {!filteredCities.length && <tr><td colSpan={5} className="p-4 text-center text-muted-foreground">No matches.</td></tr>}
                </tbody>
              </table>
            )}

            <div className="flex items-center justify-between border-t p-2">
              <Button size="sm" variant="ghost" disabled={page === 0} onClick={() => setPage((p) => p - 1)}>Previous</Button>
              <span className="font-mono text-xs">{shown.toLocaleString()} records · page {page + 1} / {pages}</span>
              <Button size="sm" variant="ghost" disabled={(page + 1) * PAGE >= shown} onClick={() => setPage((p) => p + 1)}>Next</Button>
            </div>
          </div>
        )}
        <p className="mt-3 text-xs text-muted-foreground">
          {worldDef.id === "florida" && <>Population and boundaries come from your WorldBox save. Registration estimates use a January 2025 reported statewide reference: D 31.33%, R 39.61%, Other 29.06%. Local shares and voting lean are game estimates, not official city records. Other includes no party affiliation and minor-party voters; enrollment assumes 79% adults and 85% adult enrollment. <a className="underline" href="https://dos.fl.gov/elections/data-statistics/voter-registration-statistics/voter-registration-reports/voter-registration-by-party-affiliation" target="_blank" rel="noreferrer">Registration reference</a> </>}
          {worldDef.id === "florida" ? null : worldDef.id === "alaska" ? "Population and boundaries come from your WorldBox save. Registration uses an October 2024 reported statewide reference: D 12.31%, R 23.96%, Other 63.73%; local shares are game estimates. Other combines nonpartisan, undeclared and minor-party voters. Enrollment assumes 76% adults and 85% adult enrollment. Voting lean is separately estimated. Elections follow this world's shared simulator rules, not Alaska's real top-four or ranked-choice system." : worldDef.id === "pennsylvania" || worldDef.id === "louisiana" ? `Population and boundaries come from your WorldBox save. Registration estimates use ${worldDef.id === "pennsylvania" ? "November 2024 Pennsylvania" : "February 2024 Louisiana"} statewide party proportions, with smoothed local estimates—not official city rolls. Enrollment assumes 78% adults and ${worldDef.id === "pennsylvania" ? "80" : "85"}% adult enrollment. Other includes unaffiliated and minor-party voters; voting lean is separate. Existing saves retain their prior counts until the next simulation.` : worldDef.id === "texas" ? "Texas does not register voters by party. Partisan lean is modeled; enrollment assumes 75% of each city’s population, not an official registration count." : "Partisan lean is each city's modeled Democratic/Republican split derived from its partisan voting index."}
          {worldDef.id === "alaska" && <a className="ml-1 underline" href="https://ballot-access.org/2024/10/03/new-alaska-registration-data-6/" target="_blank" rel="noreferrer">Registration reference</a>}
          {(worldDef.id === "pennsylvania" || worldDef.id === "louisiana") && <a className="ml-1 underline" href={worldDef.id === "pennsylvania" ? "https://www.pa.gov/content/dam/copapwp-pagov/en/dos/resources/voting-and-elections/voting-and-election-statistics/voter-registration-statistics/2024%20Election%20Nov..pdf" : "https://electionstatistics.sos.la.gov/Data/Registration_Statistics/statewide/2024_0201_sta_comb.pdf"} target="_blank" rel="noreferrer">Registration reference</a>}
        </p>
      </main>
    </div>
  );
}
