import { useEffect, useState } from "react";
import { ExternalLink, MapPin } from "lucide-react";
import { useWorld } from "@/lib/world";
import { loadCities, type VotingReference } from "@/lib/data";

export function VotingReferences() {
  const { world, worldDef } = useWorld();
  const [seed, setSeed] = useState<Record<string, VotingReference>>({});
  useEffect(() => {
    let live = true;
    setSeed({});
    if (worldDef.id === "norcal" || world) return;
    loadCities(worldDef).then((cities) => {
      if (live) setSeed(Object.fromEntries(Object.entries(cities).flatMap(([city, row]) => row.voting_reference ? [[city, row.voting_reference]] : [])));
    }).catch(() => {});
    return () => { live = false; };
  }, [worldDef.id, world]);
  if (worldDef.id === "norcal") return null;
  const references = world ? (world["city_voting_references"] as Record<string, VotingReference> | undefined) ?? {} : seed;
  const values = Object.values(references);
  const local = values.filter((row) => row.observations?.some((o) => o.local_weight > 0)).length;
  const years = [...new Set(values.flatMap((row) => row.years ?? [row.year]))].sort().join(" · ");
  const missing2026 = values.some((row) => row.missing_years?.includes(2026));
  return <details className="voting-references mt-4 border-y py-3 text-xs">
    <summary className="flex cursor-pointer list-none flex-wrap items-center justify-between gap-2 text-muted-foreground"><span className="flex items-center gap-2"><MapPin className="size-3.5"/>Multi-year voting baselines{years && ` · ${years}`}</span><span>{values.length ? `${local} local references · ${values.length-local} fallback references` : world ? "Applies at the next election" : "Loading references…"}</span></summary>
    <p className="mt-3 max-w-3xl leading-relaxed text-muted-foreground">Available years receive equal weight, with contested Senate/governor races averaged within midterm years (House where needed) and presidential votes in 2024. Town totals take priority; named-precinct samples blend 75% local results with 25% county or state context. Suppressed counts and conflicting precinct records are excluded, so local coverage can be incomplete. These are voting-preference estimates, not registration or guaranteed results.{missing2026 && " Verified 2026 returns are not yet included for this world; no missing results are invented."}</p>
    {values.length > 0 && <div className="mt-3 max-h-64 overflow-auto"><table className="w-full text-left text-xs"><thead><tr><th>City</th><th>Reference area</th><th>Basis / years</th><th className="text-right">R baseline</th></tr></thead><tbody>{Object.entries(references).map(([city, row]) => <tr key={city} className="border-t"><td>{city}</td><td>{row.geography}</td><td><span>{row.scope}</span><div className="mt-1 flex flex-wrap gap-2">{row.observations ? row.observations.map((o) => <a key={o.year} title={`${o.geography} · ${o.scope} · R ${o.republican_share.toFixed(1)}%`} className="text-primary underline" href={o.source_url} target="_blank" rel="noreferrer">{o.year}</a>) : row.year}</div></td><td className="text-right font-mono">{row.republican_share.toFixed(1)}%</td></tr>)}</tbody></table></div>}
    <a className="mt-3 inline-flex items-center gap-1 font-medium text-primary underline" href="https://electionlab.mit.edu/data" target="_blank" rel="noreferrer">MIT Election Data + Science Lab<ExternalLink className="size-3"/></a>
  </details>;
}