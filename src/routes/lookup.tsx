import { DemographicDetails } from "@/components/DemographicDetails";
import { displayCityName, displayPersonName } from "@/lib/display-names";
import { createFileRoute } from "@tanstack/react-router";
import { useDeferredValue, useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { AppNav } from "@/components/AppNav";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { loadProperties, type Person, type Property } from "@/lib/data";
import { useWorld } from "@/lib/world";
import { useRecords } from "@/lib/use-records";
import { PersonHistory } from "@/components/PersonHistory";
import { RecordFields } from "@/components/RecordFields";

export const Route = createFileRoute("/lookup")({
  head: () => ({
    meta: [
      { title: "House & Resident Lookup — Election World" },
      { name: "description", content: "Search world property and resident records, with complete house details, biographies and political careers." },
      { property: "og:title", content: "Election World — House & Resident Lookup" },
      { property: "og:description", content: "Search every world’s houses and residents with detailed property and biography records." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: LookupPage,
});

type Mode = "houses" | "people";

function fmtMoney(n?: number) {
  return n == null ? "—" : "$" + n.toLocaleString("en-US");
}

function LookupPage() {
  const [mode, setMode] = useState<Mode>("houses");
  const [props, setProps] = useState<Property[] | null>(null);
  const { world, worldDef } = useWorld();
  const { records, year: worldYear } = useRecords();
  const people = useMemo(() => records ? Object.values(records).map((r) => r.person) : null, [records]);
  const [page, setPage] = useState(0);
  const [q, setQ] = useState("");
  const [city, setCity] = useState("all");
  const [selHouse, setSelHouse] = useState<Property | null>(null);
  const [selPerson, setSelPerson] = useState<Person | null>(null);

  useEffect(() => {
    const name = new URLSearchParams(window.location.search).get("person");
    if (name) { setQ(name); setMode("people"); }
  }, []);

  useEffect(() => { if (world?.property_registry) setProps(Object.values(world.property_registry.cities).flatMap((c) => Object.values(c.properties)));
    let live = true; if (!world?.property_registry) { setProps(null); loadProperties(worldDef).then((d) => live && setProps(Object.values(d.cities).flatMap((c) => Object.values(c.properties)))).catch(() => live && toast.error("Couldn't load the property records")); } setSelHouse(null); setCity("all"); return () => { live = false; }; }, [world, worldDef.id]);
  useEffect(() => { const name = new URLSearchParams(window.location.search).get("person"); if (name && records?.[name]) setSelPerson(records[name].person); }, [records]);
  useEffect(() => { setPage(0); }, [q, city, mode]);
  const cities = useMemo(() => [...new Set([...Object.keys(worldDef.paths), ...(props ?? []).map((p) => p.city)])].sort(), [props, worldDef]);
  const query = useDeferredValue(q.trim().toLowerCase());

  const houseResults = useMemo(() => {
    if (!props) return [];
    const out: Property[] = [];
    for (const p of props) {
      if (city !== "all" && p.city !== city) continue;
      if (query && !`${p.address} ${p.city} ${p.type} ${p.id}`.toLowerCase().includes(query)) continue;
      out.push(p);

    }
    return out;
  }, [props, query, city]);

  const peopleResults = useMemo(() => {
    if (!people) return [];
    const out: Person[] = [];
    for (const p of people) {
      if (city !== "all" && p.home_city !== city && p.residence?.city !== city) continue;
      if (query && !`${p.name} ${displayPersonName(p.name)} ${p.party} ${p.home_city} ${p.career_status}`.toLowerCase().includes(query)) continue;
      out.push(p);

    }
    return out;
  }, [people, query, city]);

  const residents = useMemo(() => {
    if (!selHouse || !people) return [];
    return people.filter((p) => p.residence?.property_id === selHouse.id);
  }, [selHouse, people]);

  const loading = mode === "houses" ? !props : !people;
  const personRecord = selPerson ? records?.[selPerson.name] : null;

  return (
    <div className="min-h-screen bg-background">
      <AppNav />
      <main className="mx-auto max-w-6xl px-4 py-6">
        <header className="pb-3">
          <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">Republic records office</p>
          <h1 className="font-display text-4xl font-extrabold sm:text-5xl">House & Resident Lookup</h1>
          <p className="mt-1 text-muted-foreground">Republic records · as of {worldYear} · {people?.length.toLocaleString() ?? "…"} public figures</p>
        </header>
        <div className="masthead-rule" />

        <div className="mt-4 flex flex-wrap items-center gap-2">
          <Button size="sm" variant={mode === "houses" ? "default" : "outline"} onClick={() => setMode("houses")}>Houses & Properties</Button>
          <Button size="sm" variant={mode === "people" ? "default" : "outline"} onClick={() => setMode("people")}>Residents</Button>
          <Input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder={mode === "houses" ? "Search an address, street or city…" : "Search a name, party or city…"}
            className="w-64"
          />
          <Select value={city} onValueChange={setCity}>
            <SelectTrigger className="w-48"><SelectValue placeholder="All cities" /></SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All cities</SelectItem>
              {cities.map((c) => <SelectItem key={c} value={c}>{displayCityName(c)}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>

        {loading ? (
          <div className="mt-6 grid gap-4 lg:grid-cols-2"><Skeleton className="h-80" /><Skeleton className="h-80" /></div>
        ) : (
          <div className="mt-5 grid items-start gap-6 lg:grid-cols-2">
            <div className="min-w-0 overflow-hidden rounded-sm border bg-card shadow-sm">
              <div className="border-b bg-muted px-3 py-2 font-mono text-xs uppercase text-muted-foreground">
                {mode === "houses" ? `${houseResults.length.toLocaleString()} properties` : `${peopleResults.length.toLocaleString()} residents`}
              </div>
              <div className="max-h-[32rem] overflow-auto">
                {mode === "houses" ? houseResults.slice(page * 50, (page + 1) * 50).map((p) => (
                  <Button variant="ghost"
                    key={p.id}
                    onClick={() => { setSelHouse(p); setSelPerson(null); }}
                    className={`h-auto min-h-12 w-full justify-start whitespace-normal rounded-none border-b px-3 py-2 flex-wrap text-left text-sm transition-colors hover:bg-muted/60 ${selHouse?.id === p.id ? "bg-muted" : ""}`}
                  >
                    <span className="font-medium">{p.address}</span>
                    <span className="ml-2 text-muted-foreground">{displayCityName(p.city)} · {p.type}</span>
                  </Button>
                )) : peopleResults.slice(page * 50, (page + 1) * 50).map((p) => (
                  <Button variant="ghost"
                    key={p.name}
                    onClick={() => { setSelPerson(p); setSelHouse(null); }}
                    className={`h-auto min-h-12 w-full justify-start whitespace-normal rounded-none border-b px-3 py-2 flex-wrap text-left text-sm transition-colors hover:bg-muted/60 ${selPerson?.name === p.name ? "bg-muted" : ""}`}
                  >
                    <span className="font-medium" title={p.name}>{displayPersonName(p.name)}</span>
                    <span className={`ml-2 ${p.party === "Democrat" ? "text-dem" : p.party === "Republican" ? "text-rep" : "text-muted-foreground"}`}>({p.party?.[0] ?? "?"})</span>
                    <span className="ml-2 text-muted-foreground">{displayCityName(p.home_city)} · {p.career_status ?? (p.retired ? "Retired" : "Active")}</span>
                  </Button>
                ))}
                {((mode === "houses" && !houseResults.length) || (mode === "people" && !peopleResults.length)) && (
                  <p className="p-4 text-center text-sm text-muted-foreground">{worldDef.pviParty === "Republican" && mode === "houses" && !props?.length ? `No property records supplied for ${worldDef.shortName}.` : "No matches."}</p>
                )}
              </div>
              <div className="flex items-center justify-between border-t p-2"><Button size="sm" variant="ghost" disabled={page === 0} onClick={() => setPage((p) => p - 1)}>Previous</Button><span className="font-mono text-xs">{page + 1} / {Math.max(1, Math.ceil((mode === "houses" ? houseResults.length : peopleResults.length) / 50))}</span><Button size="sm" variant="ghost" disabled={(page + 1) * 50 >= (mode === "houses" ? houseResults.length : peopleResults.length)} onClick={() => setPage((p) => p + 1)}>Next</Button></div>
            </div>

            <div className="min-w-0">
              {selHouse && <HouseDetail p={selHouse} residents={residents} onPickPerson={(p) => { setSelPerson(p); setSelHouse(null); }} />}
              {selPerson && <PersonDetail p={selPerson} onPickHouse={(id) => {
                const h = props?.find((x) => x.id === id);
                if (h) { setSelHouse(h); setSelPerson(null); }
              }} />}
              {personRecord && <PersonHistory key={personRecord.person.name} record={personRecord} year={worldYear} />}
              {!selHouse && !selPerson && (
                <div className="rounded-sm border border-dashed p-10 text-center text-sm text-muted-foreground">
                  Pick a {mode === "houses" ? "property" : "resident"} to see the full record.
                </div>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function Row({ k, v }: { k: string; v?: React.ReactNode }) {
  if (v == null || v === "" || v === "—") return null;
  return (
    <div className="flex justify-between gap-4 border-b border-dashed py-1 text-sm last:border-0">
      <span className="text-muted-foreground">{k}</span>
      <span className="min-w-0 break-words text-right font-medium">{v}</span>
    </div>
  );
}

function HouseDetail({ p, residents, onPickPerson }: { p: Property; residents: Person[]; onPickPerson: (p: Person) => void }) {
  return (
    <div className="animate-in fade-in slide-in-from-top-1 min-w-0 p-1 duration-200">
      <p className="font-mono text-xs uppercase tracking-widest text-muted-foreground">{p.id} · {p.type}</p>
      <h2 className="mt-1 font-display text-2xl font-bold">{p.address}</h2>
      <p className="text-sm text-muted-foreground">{displayCityName(p.city)}, {displayCityName(p.state)}{p.zone ? ` · ${p.zone}` : ""}</p>

      <div className="mt-3">
        <Row k="Built" v={p.year_built} />
        <Row k="Style" v={p.construction?.style} />
        <Row k="Stories" v={p.stories} />
        <Row k="Living area" v={p.living_area_sqft ? `${p.living_area_sqft.toLocaleString()} sq ft` : p.floor_area_sqft ? `${p.floor_area_sqft.toLocaleString()} sq ft` : undefined} />
        <Row k="Bedrooms" v={p.bedrooms} />
        <Row k="Bathrooms" v={p.bathrooms_total} />
        <Row k="Lot" v={p.plot?.area_hectares ? `${p.plot.area_hectares} ha` : undefined} />
        <Row k="Estate class" v={p.estate_class} />
        <Row k="Assessed value" v={p.assessed_value ? fmtMoney(p.assessed_value) : undefined} />
        <Row k="Household size" v={p.household_size} />
        <Row k="Employees" v={p.employees} />
        <Row k="Terrain" v={p.terrain?.band ? `${p.terrain.band}${p.terrain.elevation_ft != null ? `, ${p.terrain.elevation_ft} ft` : ""}` : undefined} />
        <Row k="Walls" v={p.construction?.walls} />
        <Row k="Roof" v={p.construction?.roof} />
        <Row k="Build quality" v={p.construction?.build_quality} />
        <Row k="Solar" v={p.construction?.solar_kw ? `${p.construction.solar_kw} kW` : undefined} />
        <Row k="Coordinates" v={p.location?.lat ? `${p.location.lat}, ${p.location.lon}` : undefined} />
      </div>

      {!!p.features?.length && (
        <div className="mt-3 flex flex-wrap gap-1">
          {p.features.map((f) => <span key={f} className="rounded-sm bg-secondary px-2 py-0.5 text-xs">{f}</span>)}
        </div>
      )}
      {p.description && <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{p.description}</p>}

      <div className="mt-4">
        <p className="font-mono text-xs uppercase tracking-widest text-muted-foreground">Known residents</p>
        {residents.length ? residents.map((r) => (
          <Button variant="ghost" key={r.name} onClick={() => onPickPerson(r)} className="mt-1 h-auto min-h-10 w-full justify-start whitespace-normal rounded-sm border px-2 py-2 text-left text-sm transition-colors hover:bg-muted/60">
            {displayPersonName(r.name)} <span className={r.party === "Democrat" ? "text-dem" : "text-rep"}>({r.party?.[0]})</span>
            <span className="ml-2 text-muted-foreground">{r.career_status ?? "Active"}</span>
          </Button>
        )) : <p className="mt-1 text-sm text-muted-foreground">No public figures on record at this address.</p>}
      </div>
      <details className="mt-5 border-t pt-3"><summary className="cursor-pointer text-sm font-medium">Complete property record</summary><RecordFields value={p} /></details>
    </div>
  );
}

function IdeologyBar({ label, value }: { label: string; value?: number | undefined }) {
  if (value == null) return null;
  return (
    <div className="flex items-center gap-2 text-xs">
      <span className="w-20 text-muted-foreground">{label}</span>
      <div className="h-2 flex-1 overflow-hidden rounded-full bg-muted">
        <div className="h-full rounded-full bg-primary transition-all duration-500" style={{ width: `${Math.min(100, Math.max(0, value))}%` }} />
      </div>
      <span className="w-8 text-right font-mono">{Math.round(value)}</span>
    </div>
  );
}

function PersonDetail({ p, onPickHouse }: { p: Person; onPickHouse: (id: string) => void }) {
  return (
    <div className="animate-in fade-in slide-in-from-top-1 min-w-0 p-1 duration-200">
      <p className="font-mono text-xs uppercase tracking-widest text-muted-foreground">{p.career_status ?? (p.retired ? "Retired" : "Active")}{p.party ? ` · ${p.party}` : ""}</p>
      <h2 className="mt-1 font-display text-2xl font-bold">{displayPersonName(p.name)}</h2>
      <p className="text-sm text-muted-foreground">
        {p.gender} · b. {p.birth_year}{p.death_year ? ` · d. ${p.death_year}` : p.age != null ? ` · age ${p.age}` : ""} · {displayCityName(p.home_city)}, {displayCityName(p.home_state)}
      </p>

      <div className="mt-3">
        <Row k="Party" v={p.party} />
        <Row k="Quality" v={p.quality} /><DemographicDetails person={p}/>
        <Row k="Religion" v={p.religion} />
        <Row k="Pre-politics career" v={p.pre_politics_career} />
        <Row k="University" v={p.university} />
        <Row k="Net worth" v={p.net_worth ? fmtMoney(p.net_worth) : undefined} />
        <Row k="Ideology" v={p.ideology?.classification} />
      </div>

      {p.ideology && (
        <div className="mt-3 space-y-1">
          <IdeologyBar label="Overall" value={p.ideology.overall} />
          <IdeologyBar label="Social" value={p.ideology.social} />
          <IdeologyBar label="Economic" value={p.ideology.economic} />
          <IdeologyBar label="Foreign" value={p.ideology.foreign} />
        </div>
      )}

      {p.residence?.address && (
        <div className="mt-4">
          <p className="font-mono text-xs uppercase tracking-widest text-muted-foreground">Residence</p>
          <Button variant="ghost"
            onClick={() => p.residence?.property_id && onPickHouse(p.residence.property_id)}
            className="mt-1 h-auto min-h-10 w-full justify-start whitespace-normal rounded-sm border px-2 py-2 text-left text-sm transition-colors hover:bg-muted/60"
          >
            {p.residence.address}
            {p.residence.estate_class && <span className="ml-2 text-muted-foreground">{p.residence.estate_class}</span>}
          </Button>
        </div>
      )}
      <details className="mt-5 border-t pt-3"><summary className="cursor-pointer text-sm font-medium">Complete biography</summary><RecordFields value={p} /></details>
    </div>
  );
}
