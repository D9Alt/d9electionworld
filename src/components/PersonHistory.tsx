import { displaySeatLabel } from "@/lib/display-names";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { RecordFields } from "./RecordFields";
import type { PersonRecord } from "@/lib/records";
import { candidateVotes, popularVoteTotal, voteCountLabel } from "@/lib/elections";

export function PersonHistory({ record, year }: { record: PersonRecord; year: number }) {
  const [limit, setLimit] = useState(20);
  const wins = record.elections.filter((e) => e.won).length;
  return <div className="mt-6 space-y-6 border-t pt-5">
    <div className="grid grid-cols-3 gap-3 font-mono text-sm"><div><strong className="block text-xl">{record.elections.length}</strong><span className="text-muted-foreground">Elections</span></div><div><strong className="block text-xl">{wins}</strong><span className="text-muted-foreground">Wins</span></div><div><strong className="block text-xl">{record.tenures.length}</strong><span className="text-muted-foreground">Tenures</span></div></div>
    <section><h3 className="font-display text-xl font-bold">Tenure history</h3>
      {record.tenures.map((t, i) => <details key={`${t.seatId}:${i}`} className="border-b py-3"><summary className="cursor-pointer text-sm"><span className="font-mono">{t.start_year}–{t.end_year ?? "Present"}</span><span className="ml-2">{displaySeatLabel(t.seatId)}</span><span className="block text-xs text-muted-foreground">{Math.max(0, (t.end_year ?? year) - t.start_year)} years · {t.party}</span></summary><RecordFields value={t} /></details>)}
      {!record.tenures.length && <p className="mt-2 text-sm text-muted-foreground">No recorded office tenure.</p>}
    </section>
    <section><h3 className="font-display text-xl font-bold">Election history</h3>
      {record.elections.slice(0, limit).map((e) => <details key={e.id} className="border-b py-3"><summary className="cursor-pointer text-sm"><span className="font-mono">{e.race.year}</span><span className={`ml-2 font-semibold ${e.won ? "text-foreground" : "text-muted-foreground"}`}>{e.won ? "Won" : "Lost"}</span><span className="ml-2">{e.candidate.percent?.toFixed(2) ?? "—"}% · {voteCountLabel(candidateVotes(e.race, e.candidate))}</span><span className="block text-xs text-muted-foreground">{displaySeatLabel(e.seatId)} · {e.race.election_type ?? "Regular"} · margin {e.race.margin.toFixed(2)}% · Popular vote: {voteCountLabel(popularVoteTotal(e.race))}</span></summary><div className="mt-2"><RecordFields value={e.race} /></div></details>)}
      {!record.elections.length && <p className="mt-2 text-sm text-muted-foreground">No recorded election appearances.</p>}
      {limit < record.elections.length && <Button variant="outline" size="sm" className="mt-3" onClick={() => setLimit((n) => n + 20)}>More elections ({record.elections.length - limit} remaining)</Button>}
    </section>
  </div>;
}