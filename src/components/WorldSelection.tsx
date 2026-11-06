import { useState } from "react";
import { ArrowUpRight, Check, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { RegionMap } from "./RegionMap";
import { WORLDS } from "@/lib/worlds";
import { useWorld } from "@/lib/world";

export function WorldSelection({ onChoose }: { onChoose: () => void }) {
  const { worldDef, setWorldId, loading } = useWorld();
  const [query, setQuery] = useState("");
  return <div className="mx-auto w-full max-w-6xl px-4 pb-10 pt-6 sm:px-8">
    <div className="flex flex-wrap items-end justify-between gap-4 border-b pb-6">
      <div><p className="eyebrow">Election World</p><h2 className="mt-2 font-display text-4xl font-extrabold">Choose your world</h2></div>
      <div className="relative w-full sm:w-64"><Search className="absolute left-3 top-3 size-4 text-muted-foreground"/><Input aria-label="Search worlds" placeholder="Search worlds" className="pl-9" value={query} onChange={(e) => setQuery(e.target.value)}/></div>
    </div>
    <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
      {WORLDS.filter((world) => world.name.toLowerCase().includes(query.toLowerCase())).map((world) => <Button key={world.id} variant="outline" disabled={loading} className={`world-tile h-auto flex-col items-stretch gap-0 whitespace-normal p-0 text-left ${world.id === worldDef.id ? "border-primary bg-secondary" : ""}`} onClick={() => { setWorldId(world.id); onChoose(); }}>
        <div className="flex aspect-[4/3] items-center justify-center overflow-hidden border-b p-4"><div className="pointer-events-none w-full max-w-36"><RegionMap world={world} cityRaces={{}} selected={null} onSelect={() => {}}/></div></div>
        <div className="flex min-h-20 items-center justify-between gap-2 p-3"><span className="min-w-0"><span className="block font-semibold">{world.shortName}</span><span className="mt-1 block text-xs font-normal text-muted-foreground">{Object.keys(world.paths).length} cities · {Object.keys(world.states).length} regions</span></span>{world.id === worldDef.id ? <Check className="shrink-0 text-primary"/> : <ArrowUpRight className="shrink-0 text-muted-foreground"/>}</div>
      </Button>)}
    </div>
    {!WORLDS.some((world) => world.name.toLowerCase().includes(query.toLowerCase())) && <p className="py-12 text-center text-muted-foreground">No matching worlds.</p>}
  </div>;
}