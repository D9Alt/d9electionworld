import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { AppNav } from "@/components/AppNav";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { loadPeople, loadProperties, type Person, type Property } from "@/lib/data";

export const Route = createFileRoute("/lookup")({
  head: () => ({
    meta: [
      { title: "House & Resident Lookup — NorCal Election Simulator" },
      { name: "description", content: "Look up any house or resident in the Republic of Northern California, with full property and biography details." },
      { property: "og:title", content: "NorCal House & Resident Lookup" },
      { property: "og:description", content: "Search every house and resident in Northern California." },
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
  const [people, setPeople] = useState<Person[] | null>(null);
  const [q, setQ] = useState("");
  const [city, setCity] = useState("all");
  const [selHouse, setSelHouse] = useState<Property | null>(null);
  const [selPerson, setSelPerson] = useState<Person | null>(null);

  useEffect(() => {
    loadProperties()
      .then((d) => setProps(Object.values(d.cities).flatMap((c) => Object.values(c.properties))))
      .catch(() => toast.error("Couldn't load the property records"));
    loadPeople()
      .then((d) => setPeople(Object.values(d)))
      .catch(() => toast.error("Couldn't load the resident records"));
  }, []);

  const cities = useMemo(() => [...new Set((props ?? []).map((p) => p.city))].sort(), [props]);
  const query = q.trim().toLowerCase();

  const houseResults = useMemo(() => {
    if (!props) return [];
    const out: Property[] = [];
    for (const p of props) {
      if (city !== "all" && p.city !== city) continue;
      if (query && !`${p.address} ${p.city} ${p.type} ${p.id}`.toLowerCase().includes(query)) continue;
      out.push(p);
      if (out.length >= 50) break;
    }
    return out;
  }, [props, query, city]);

  const peopleResults = useMemo(() => {
    if (!people) return [];
    const out: Person[] = [];
    for (const p of people) {
      if (city !== "all" && p.home_city !== city && p.residence?.city !== city) continue;
      if (query && !`${p.name} ${p.party} ${p.home_city} ${p.career_status}`.toLowerCase().includes(query)) continue;
      out.push(p);
      if (out.length >= 50) break;
    }
    return out;
  }, [people, query, city]);

  const residents = useMemo(() => {
    if (!selHouse || !people) return [];
    return people.filter((p) => p.residence?.property_id === selHouse.id);
  }, [selHouse, people]);

  const loading = mode === "houses" ? !props : !people;

  return (
    <div className="min-h-screen bg-background">
      <AppNav />
      <main className="mx-auto max-w-6xl px-4 py-6">
        <header className="pb-3">
          <p className="font-mono text-xs uppercase tracking-[0.3em] text-muted-foreground">Republic records office</p>
          <h1 className="font-display text-4xl font-extrabold sm:text-5xl">House & Resident Lookup</h1>
          <p className="mt-1 text-muted-foreground">Every property and every known resident in the Republic, as of 2226.</p>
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
              {cities.map((c) => <SelectItem key={c} value={c}>{c}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>

        {loading ? (
          <div className="mt-6 grid gap-4 lg:grid-cols-2"><Skeleton className="h-80" /><Skeleton className="h-80" /></div>
        ) : (
          <div className="mt-5 grid gap-6 lg:grid-cols-2">
            <div className="overflow-hidden rounded-sm border bg-card shadow-sm">
              <div className="border-b bg-muted px-3 py-2 font-mono text-xs uppercase text-muted-foreground">
                {mode === "houses" ? `${houseResults.length}${houseResults.length === 50 ? "+" : ""} properties` : `${peopleResults.length}${peopleResults.length === 50 ? "+" : ""} residents`}
              </div>
              <div className="max-h-[32rem] overflow-auto">
                {mode === "houses" ? houseResults.map((p) => (
                  <button
                    key={p.id}
                    onClick={() => { setSelHouse(p); setSelPerson(null); }}
                    className={`block w-full border-b px-3 py-2 text-left text-sm transition-colors hover:bg-muted/60 ${selHouse?.id === p.id ? "bg-muted" : ""}`}
                  >
                    <span className="font-medium">{p.address}</span>
                    <span className="ml-2 text-muted-foreground">{p.city} · {p.type}</span>
                  </button>
                )) : peopleResults.map((p) => (
                  <button
                    key={p.name}
                    onClick={() => { setSelPerson(p); setSelHouse(null); }}
                    className={`block w-full border-b px-3 py-2 text-left text-sm transition-colors hover:bg-muted/60 ${selPerson?.name === p.name ? "bg-muted" : ""}`}
                  >
                    <span className="font-medium">{p.name}</span>
                    <span className={`ml-2 ${p.party === "Democrat" ? "text-dem" : p.party === "Republican" ? "text-rep" : "text-muted-foreground"}`}>({p.party?.[0] ?? "?"})</span>
                    <span className="ml-2 text-muted-foreground">{p.home_city} · {p.career_status ?? (p.retired ? "Retired" : "Active")}</span>
                  </button>
                ))}
                {((mode === "houses" && !houseResults.length) || (mode === "people" && !peopleResults.length)) && (
                  <p className="p-4 text-center text-sm text-muted-foreground">No matches.</p>
                )}
              </div>
            </div>

            <div>
              {selHouse && <HouseDetail p={selHouse} residents={residents} onPickPerson={(p) => { setSelPerson(p); setSelHouse(null); }} />}
              {selPerson && <PersonDetail p={selPerson} onPickHouse={(id) => {
                const h = props?.find((x) => x.id === id);
                if (h) { setSelHouse(h); setSelPerson(null); }
              }} />}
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
      <span className="text-right font-medium">{v}</span>
    </div>
  );
}

function HouseDetail({ p, residents, onPickPerson }: { p: Property; residents: Person[]; onPickPerson: (p: Person) => void }) {
  return (
    <div className="animate-in fade-in slide-in-from-top-1 rounded-sm border bg-card p-4 shadow-sm duration-200">
      <p className="font-mono text-xs uppercase tracking-widest text-muted-foreground">{p.id} · {p.type}</p>
      <h2 className="mt-1 font-display text-2xl font-bold">{p.address}</h2>
      <p className="text-sm text-muted-foreground">{p.city}, {p.state}{p.zone ? ` · ${p.zone}` : ""}</p>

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
          <button key={r.name} onClick={() => onPickPerson(r)} className="mt-1 block w-full rounded-sm border px-2 py-1 text-left text-sm transition-colors hover:bg-muted/60">
            {r.name} <span className={r.party === "Democrat" ? "text-dem" : "text-rep"}>({r.party?.[0]})</span>
            <span className="ml-2 text-muted-foreground">{r.career_status ?? "Active"}</span>
          </button>
        )) : <p className="mt-1 text-sm text-muted-foreground">No public figures on record at this address.</p>}
      </div>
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
    <div className="animate-in fade-in slide-in-from-top-1 rounded-sm border bg-card p-4 shadow-sm duration-200">
      <p className="font-mono text-xs uppercase tracking-widest text-muted-foreground">{p.career_status ?? (p.retired ? "Retired" : "Active")}{p.party ? ` · ${p.party}` : ""}</p>
      <h2 className="mt-1 font-display text-2xl font-bold">{p.name}</h2>
      <p className="text-sm text-muted-foreground">
        {p.gender} · b. {p.birth_year}{p.death_year ? ` · d. ${p.death_year}` : p.age != null ? ` · age ${p.age}` : ""} · {p.home_city}, {p.home_state}
      </p>

      <div className="mt-3">
        <Row k="Party" v={p.party} />
        <Row k="Quality" v={p.quality} />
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
          <button
            onClick={() => p.residence?.property_id && onPickHouse(p.residence.property_id)}
            className="mt-1 block w-full rounded-sm border px-2 py-1 text-left text-sm transition-colors hover:bg-muted/60"
          >
            {p.residence.address}
            {p.residence.estate_class && <span className="ml-2 text-muted-foreground">{p.residence.estate_class}</span>}
          </button>
        </div>
      )}
    </div>
  );
}
