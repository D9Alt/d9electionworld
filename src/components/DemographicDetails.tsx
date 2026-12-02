import { demographicProfile, type DemographicPerson } from "@/lib/demographics";
import { useWorld } from "@/lib/world";

export function DemographicDetails({ person, compact = false }: { person: DemographicPerson; compact?: boolean }) {
  const { worldDef } = useWorld();
  const profile = demographicProfile(worldDef.id, person);
  if (!profile) return null;
  return <div className={compact ? "mt-2 text-xs text-muted-foreground" : "mt-3 border-y py-3 text-sm"}>
    <p><span className="text-muted-foreground">Simulated demographic group</span> · {profile.group}</p>
    {!compact && <><p className="mt-1"><span className="text-muted-foreground">Race / ethnicity</span> · {profile.race} · {profile.ethnicity}</p><p className="mt-1"><span className="text-muted-foreground">Culture</span> · {profile.culture}</p></>}
    <p className="mt-1 text-xs text-muted-foreground">{profile.reference.scope === "world rule" ? "Fictional-world demographic rule" : <>{profile.reference.period} ACS · {profile.reference.geography}{profile.reference.scope === "statewide fallback" ? " · statewide fallback" : ""}{profile.reference.source_url && <> · <a className="text-primary underline" href={profile.reference.source_url} target="_blank" rel="noreferrer">Source</a></>}</>}</p>
  </div>;
}