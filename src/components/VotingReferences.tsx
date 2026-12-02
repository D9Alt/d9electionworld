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
  const local = values.filter((row) => row.scope === "county").length;
  return <details className="voting-references mt-4 border-y py-3 text-xs">
    <summary className="flex cursor-pointer list-none flex-wrap items-center justify-between gap-2 text-muted-foreground"><span className="flex items-center gap-2"><MapPin className="size-3.5"/>2024 voting references</span><span>{values.length ? `${local} county proxies · ${values.length-local} statewide fallbacks` : world ? "Applies at the next election" : "Loading references…"}</span></summary>
    <p className="mt-3 max-w-3xl leading-relaxed text-muted-foreground">Research-compiled 2024 presidential results approximate voting preference, not party registration or city election returns. County averages can differ substantially from individual cities; unmatched places use a coarse statewide fallback. Alaska uses statewide results because its returns are reported by House district.</p>
    {values.length > 0 && <div className="mt-3 max-h-56 overflow-auto"><table className="w-full text-left text-xs"><thead><tr><th>City</th><th>Reference area</th><th>Basis</th><th className="text-right">R two-party</th></tr></thead><tbody>{Object.entries(references).map(([city, row]) => <tr key={city} className="border-t"><td>{city}</td><td>{row.geography}</td><td>{row.scope}</td><td className="text-right font-mono">{row.republican_share.toFixed(1)}%</td></tr>)}</tbody></table></div>}
    <a className="mt-3 inline-flex items-center gap-1 font-medium text-primary underline" href="https://github.com/tonmcg/US_County_Level_Election_Results_08-24" target="_blank" rel="noreferrer">Election data and methodology<ExternalLink className="size-3"/></a>
  </details>;
}