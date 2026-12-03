import { PrimaryResults } from "@/components/PrimaryResults";
import { displayCityName, displayPersonName, displaySeatLabel } from "@/lib/display-names";
import { RegionMap } from "@/components/RegionMap";
import { Fragment, useRef, useState } from "react";
import { RecordFields } from "@/components/RecordFields";
import { RATING_VAR, candidateVotes, popularVoteTotal, voteCountLabel, type RaceView } from "@/lib/elections";
import type { WorldDef } from "@/lib/worlds";

const LEGEND = ["Solid Blue", "Likely Blue", "Lean Blue", "Very Close Blue", "Very Close Red", "Lean Red", "Likely Red", "Solid Red"];

interface Props {
  races: RaceView[];
  cityRaces: Record<string, RaceView | undefined>;
  office: string;
  year: number;
  selected: string | null;
  onSelect: (city: string) => void;
  world: WorldDef;
}

export function ElectionResults({ races, cityRaces, office, year, selected, onSelect, world }: Props) {
  let dem = 0, rep = 0, flipsD = 0, flipsR = 0;
  for (const r of races) {
    if (r.winner_party === "Democrat") { dem++; if (r.flipped) flipsD++; }
    if (r.winner_party === "Republican") { rep++; if (r.flipped) flipsR++; }
  }
  const sel = selected ? cityRaces[selected] : undefined;
  const [hovered, setHovered] = useState<string | null>(null);
  const [tip, setTip] = useState<{ x: number; y: number }>({ x: 0, y: 0 });
  const mapBox = useRef<HTMLDivElement>(null);
  const hoverRace = hovered ? cityRaces[hovered] : undefined;

  return (
    <section className="grid animate-in fade-in duration-300 gap-6 lg:grid-cols-[1.1fr_1fr]">
      <div>
        <div className="flex items-baseline justify-between font-mono text-sm">
          <span className="font-semibold text-dem">D {dem}{flipsD ? ` (+${flipsD} flips)` : ""}</span>
          <span className="text-muted-foreground">{office} · {year}</span>
          <span className="font-semibold text-rep">R {rep}{flipsR ? ` (+${flipsR} flips)` : ""}</span>
        </div>
        <div
          ref={mapBox}
          className="relative mt-2 rounded-sm border bg-card p-3 shadow-sm"
          onMouseMove={(e) => {
            const box = mapBox.current?.getBoundingClientRect();
            if (box) setTip({ x: e.clientX - box.left, y: e.clientY - box.top });
          }}
          onMouseLeave={() => setHovered(null)}
        >
          <RegionMap world={world} cityRaces={cityRaces} selected={selected} onSelect={onSelect} onHover={setHovered} />
          {hovered && (
            <div
              className="pointer-events-none absolute z-10 w-60 rounded-sm border bg-popover p-3 text-sm shadow-lg"
              style={{
                left: Math.min(tip.x + 14, (mapBox.current?.clientWidth ?? 300) - 250),
                top: Math.max(tip.y - 10, 4),
              }}
            >
              <p className="font-display text-base font-bold leading-tight">{displayCityName(hovered)}</p>
              {hoverRace ? (
                <>
                  <p className="mt-0.5 font-mono text-[10px] uppercase tracking-widest text-muted-foreground">
                    {displaySeatLabel(hoverRace.seatId)} · {hoverRace.year}
                  </p>
                  <p className="mt-1 text-xs text-muted-foreground">
                    {hoverRace.rating}
                    {hoverRace.flipped ? ` · FLIP from ${hoverRace.previousParty}` : ""}
                    {hoverRace.election_type && hoverRace.election_type !== "Regular" ? ` · ${hoverRace.election_type}` : ""}
                  </p>
                  <div className="mt-2 space-y-1">
                    {[...hoverRace.candidates].filter((c) => c !== null).sort((a, b) => (b.percent ?? 0) - (a.percent ?? 0)).map((c, i) => (
                      <div key={`${c.name}:${i}`}>
                        <div className="flex justify-between gap-2 font-mono text-xs">
                          <span className="truncate">
                            {c.name === hoverRace.winner ? "✓ " : ""}{displayPersonName(c.name)}{" "}
                            <span className={c.party === "Democrat" ? "text-dem" : c.party === "Republican" ? "text-rep" : "text-muted-foreground"}>({c.party?.[0] ?? "?"})</span>
                          </span>
                          <span>{c.percent?.toFixed(1) ?? "—"}%</span>
                        </div>
                        <div className="mt-0.5 h-1 overflow-hidden rounded-full bg-muted">
                          <div
                            className={`h-full rounded-full ${c.party === "Democrat" ? "bg-dem" : c.party === "Republican" ? "bg-rep" : "bg-muted-foreground"}`}
                            style={{ width: `${Math.min(100, c.percent ?? 0)}%` }}
                          />
                        </div>
                        <p className="text-xs text-muted-foreground">{voteCountLabel(candidateVotes(hoverRace, c))}</p>
                      </div>
                    ))}
                  </div>
                  <p className="mt-2 border-t pt-1 font-mono text-[10px] text-muted-foreground">
                    Popular vote: {voteCountLabel(popularVoteTotal(hoverRace))}<br/>
                    Margin {hoverRace.winner_party?.[0] ?? "T"}+{hoverRace.margin.toFixed(1)} · {hoverRace.incumbent_status}
                  </p>
                </>
              ) : (
                <p className="mt-1 text-xs text-muted-foreground">No {office.toLowerCase()} race here in {year}.</p>
              )}
            </div>
          )}
        </div>
        <div className="mt-3 grid grid-cols-4 gap-1 text-[10px] sm:text-xs">
          {LEGEND.map((l) => (
            <div key={l} className="flex items-center gap-1">
              <span className="h-3 w-3 shrink-0 border border-foreground/40" style={{ background: RATING_VAR[l] }} />{l}
            </div>
          ))}
        </div>
        <p className="mt-2 text-xs text-muted-foreground">Striped = seat flipped from the previous election. Labels show winner and margin. Pale = no race this year. Tap a city for details.</p>
        {sel && (
          <div className="mt-3 animate-in fade-in slide-in-from-top-1 rounded-sm border bg-card p-3 text-sm duration-200">
            <p className="font-display text-lg">{displayCityName(selected)} — {displaySeatLabel(sel.seatId)}</p>
            <div className="mt-1 space-y-1">
              <p className="text-muted-foreground">{sel.rating}{sel.flipped ? ` · FLIP from ${sel.previousParty}` : ""} · {sel.incumbent_status}</p>
              {sel.candidates.map((c, i) => c ? (
                <div key={`${c.name}:${i}`} className="flex justify-between gap-2 font-mono text-xs">
                  <a className="hover:underline" href={`/lookup?person=${encodeURIComponent(c.name)}`}>{c.name === sel.winner ? "✓ " : ""}{displayPersonName(c.name)} ({c.party?.[0]}) · {displayCityName(c.city)}</a>
                  <span className="shrink-0 text-right">{c.percent?.toFixed(1)}%<span className="block text-muted-foreground">{voteCountLabel(candidateVotes(sel, c))}</span></span>
                </div>
              ) : null)}
              <PrimaryResults results={sel.primary_results}/><p className="pt-2 text-xs text-muted-foreground">Popular vote: {voteCountLabel(popularVoteTotal(sel))}</p>
            </div>
          </div>
        )}
      </div>

      <div className="min-w-0 overflow-x-auto rounded-sm border bg-card shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-muted text-left font-mono text-xs uppercase">
            <tr><th className="p-2">Seat</th><th className="p-2">Winner</th><th className="p-2 text-right">Margin</th></tr>
          </thead>
          <tbody>
            {[...races].sort((a, b) => a.seat.localeCompare(b.seat)).map((r) => (
              <Fragment key={r.seatId}><tr className="border-t transition-colors hover:bg-muted/50">
                <td className="p-2">
                  <span className="mr-2 inline-block h-2.5 w-2.5" style={{ background: RATING_VAR[r.rating] }} />
                  {displaySeatLabel(r.seat)}
                  {r.flipped && <span className="ml-2 rounded-sm bg-accent px-1 font-mono text-[10px] font-semibold">FLIP</span>}
                  {r.election_type && r.election_type !== "Regular" && <span className="ml-1 font-mono text-[10px] text-muted-foreground">{r.election_type}</span>}
                </td>
                <td className="p-2">{displayPersonName(r.winner)} <span className={r.winner_party === "Democrat" ? "text-dem" : "text-rep"}>({r.winner_party?.[0]})</span></td>
                <td className="p-2 text-right font-mono">{r.margin.toFixed(1)}%<span className="mt-1 block text-[10px] text-muted-foreground">Popular vote: {voteCountLabel(popularVoteTotal(r))}</span></td>
              </tr><tr><td colSpan={3} className="px-2 pb-2"><details><summary className="cursor-pointer text-xs text-muted-foreground">Candidates & full race record</summary><div className="py-2">{r.candidates.map((candidate, index) => candidate ? <a key={index} className="mb-1 block text-sm hover:underline" href={`/lookup?person=${encodeURIComponent(candidate.name)}`} title={candidate.name}>{displayPersonName(candidate.name)} · {candidate.party} · {candidate.percent?.toFixed(2) ?? "—"}% · {voteCountLabel(candidateVotes(r, candidate))}</a> : null)}<RecordFields value={r} /></div></details></td></tr></Fragment>
            ))}
            {!races.length && <tr><td colSpan={3} className="p-4 text-center text-muted-foreground">No {office.toLowerCase()} races in {year}.</td></tr>}
          </tbody>
        </table>
      </div>
    </section>
  );
}
