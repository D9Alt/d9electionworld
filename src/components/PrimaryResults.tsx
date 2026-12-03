import type { RaceRecord } from "@/lib/elections";
import { displayPersonName } from "@/lib/display-names";

export function PrimaryResults({ results }: { results: RaceRecord["primary_results"] }) {
  if (!results) return null;
  return <details className="my-3 border-y py-3"><summary className="cursor-pointer text-xs font-medium">Primary results</summary><div className="mt-3 grid gap-4 sm:grid-cols-2">{Object.entries(results).map(([party, result]) => <div key={party} className="text-xs"><p className={party === "Democrat" ? "font-semibold text-dem" : "font-semibold text-rep"}>{party} · {result.unopposed ? "Unopposed" : `${result.total_votes.toLocaleString()} votes`}</p><p className="mt-1 font-medium">Nominee · {displayPersonName(result.winner)}</p>{!result.unopposed && result.candidates.map((candidate) => <p key={candidate.name} className="mt-1 text-muted-foreground">{displayPersonName(candidate.name)} · {candidate.votes.toLocaleString()} votes</p>)}</div>)}</div></details>;
}