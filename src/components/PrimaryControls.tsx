import { Minus, Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Slider } from "@/components/ui/slider";
import { displayPersonName } from "@/lib/display-names";
import type { CandidateScandal, PrimaryView, SandboxCandidate } from "@/lib/pyodide-sim";

export function PrimaryControls({ party, view, campaign, onChange, disabled }: {
  party: string; view: PrimaryView; campaign: CandidateScandal;
  onChange: (campaign: CandidateScandal) => void; disabled: boolean;
}) {
  const candidates = campaign.primary_candidates ?? view.candidates;
  function edit(index: number, patch: Partial<SandboxCandidate>) {
    onChange({ ...campaign, primary_candidates: candidates.map((candidate, i) => i === index ? { ...candidate, ...patch } : candidate) });
  }
  function resize(count: number) {
    onChange({ ...campaign, primary_candidates: view.pool.slice(0, count).map((candidate, index) => candidates[index] ?? candidate) });
  }
  return <div className="mb-4 border-b pb-4">
    <div className="flex items-center justify-between gap-2"><p className="text-xs font-semibold">{party} primary · {view.unopposed ? "Unopposed" : `${candidates.length} candidates`}</p><div className="flex items-center gap-1"><Button variant="ghost" size="icon" className="size-7" aria-label={`Remove ${party} primary challenger`} title="Remove challenger" disabled={disabled || candidates.length <= 1} onClick={() => resize(candidates.length-1)}><Minus/></Button><output className="w-5 text-center font-mono text-xs">{candidates.length}</output><Button variant="ghost" size="icon" className="size-7" aria-label={`Add ${party} primary challenger`} title="Add challenger" disabled={disabled || candidates.length >= 3} onClick={() => resize(candidates.length+1)}><Plus/></Button></div></div>
    {view.result ? <div className="mt-2 text-xs"><p className="font-semibold">Nominee · {displayPersonName(view.result.winner)}</p><p className="mt-1 text-muted-foreground">{view.unopposed ? "Nominated unopposed" : `${view.result.total_votes.toLocaleString()} primary votes`}</p>{view.result.candidates.map((candidate) => <p key={candidate.name} className="mt-1 text-muted-foreground">{displayPersonName(candidate.name)} · {candidate.votes.toLocaleString()} votes</p>)}</div> : candidates.length > 1 && <div className="mt-2 space-y-3">{candidates.map((candidate, index) => <div key={index} className="border-t pt-2"><Input aria-label={`${party} primary candidate ${index+1} name`} value={candidate.name} disabled={disabled} onChange={(e) => edit(index, { name: e.target.value })}/><div className="mt-2 flex justify-between text-xs"><label>Quality</label><output>{candidate.quality}</output></div><Slider className="my-2" aria-label={`${party} primary candidate ${index+1} quality`} min={0} max={100} step={1} value={[candidate.quality]} disabled={disabled} onValueChange={(v) => edit(index, { quality: v[0] ?? 50 })}/><label className="mb-1 block text-xs">Primary funds · USD</label><Input aria-label={`${party} primary candidate ${index+1} fundraising`} type="number" min={0} max={1000000000} step={1000} disabled={disabled} value={candidate.fundraising ?? 0} onChange={(e) => { const value = Number(e.target.value); if (Number.isFinite(value)) edit(index, { fundraising: Math.min(1000000000, Math.max(0, value)) }); }}/></div>)}</div>}
    {!view.result && candidates.length > 1 && <details className="mt-3 text-xs"><summary className="cursor-pointer text-muted-foreground">Primary polls · 3 simulated sources</summary><div className="mt-2 space-y-2">{view.poll_sources.map((poll) => <div key={poll.source}><p className="font-semibold">{poll.source} · ±{poll.margin_of_error.toFixed(1)} pp</p>{poll.candidates.map((c) => <p key={c.name} className="text-muted-foreground">{displayPersonName(c.name)} · {c.percent.toFixed(1)}%</p>)}<p className="text-muted-foreground">Undecided {poll.undecided_percent.toFixed(1)}% · n={poll.sample_size}</p></div>)}</div></details>}
  </div>;
}