import { useEffect, useMemo, useState } from "react";
import { loadElections, loadPeople, loadPolitical, type ElectionsData, type Person, type PoliticalData } from "./data";
import { buildRecords } from "./records";
import { useWorld } from "./world";

export function useRecords() {
  const { world, loading, worldDef } = useWorld();
  const [seed, setSeed] = useState<{ people: Record<string, Person>; elections: ElectionsData; political: PoliticalData } | null>(null);
  const [error, setError] = useState(false);
  useEffect(() => {
    let live = true; setSeed(null); setError(false);
    Promise.all([loadPeople(worldDef), loadElections(worldDef), loadPolitical(worldDef)])
      .then(([people, elections, political]) => { if (live) setSeed({ people, elections, political }); })
      .catch(() => { if (live) setError(true); });
    return () => { live = false; };
  }, [worldDef.id]);
  const people = world?.politicians ?? seed?.people;
  const elections = world ?? seed?.elections;
  const political = world ?? seed?.political;
  const records = useMemo(() => people && elections && political ? buildRecords(people, elections, political) : null, [people, elections, political]);
  return { records, elections, political, loading: loading || !records, error, year: world?.year ?? seed?.elections.year ?? worldDef.firstYear };
}
