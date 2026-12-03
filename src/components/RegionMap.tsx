import { displayCityName } from "@/lib/display-names";
import { RATING_VAR, type RaceView } from "@/lib/elections";
import type { WorldDef } from "@/lib/worlds";

interface Props {
  world: WorldDef;
  cityRaces: Record<string, RaceView | undefined>;
  selected: string | null;
  onSelect: (city: string) => void;
  onHover?: (city: string | null) => void;
}

export function RegionMap({ world, cityRaces, selected, onSelect, onHover }: Props) {
  return (
    <svg viewBox={world.viewBox} className="h-auto w-full" role="img" aria-label={`Map of ${world.name} election results`}>
      <defs>
        <pattern id="flip-hatch" width="1.4" height="1.4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="0.45" height="1.4" fill="var(--flip-mark)" />
        </pattern>
      </defs>
      <g transform={world.id === "norcal" ? "translate(-3)" : undefined} shapeRendering="crispEdges">
        {Object.entries(world.paths).map(([city, p]) => {
          const r = cityRaces[city];
          const fill = r ? RATING_VAR[r.rating] : "var(--no-race)";
          return (
            <g
              key={city}
              onClick={() => onSelect(city)}
              onMouseEnter={() => onHover?.(city)}
              onMouseLeave={() => onHover?.(null)}
              className="cursor-pointer"
            >
              <path
                id={city.replace(".", "")}
                d={p.d}
                fill={fill}
                stroke="var(--map-border)"
                strokeWidth={selected === city ? 0.45 : 0.1}
                strokeLinejoin="miter"
                className="transition-[fill] duration-500"
              >
                <title>
                  {r ? `${displayCityName(city)} — ${r.rating}, ${r.winner_party ?? "Tie"} +${r.margin.toFixed(1)}${r.flipped ? " (FLIP)" : ""}` : `${displayCityName(city)} — no race`}
                </title>
              </path>
              {r?.flipped && <path d={p.d} fill="url(#flip-hatch)" pointerEvents="none" />}
            </g>
          );
        })}
        {Object.entries(world.paths).map(([city, p]) => {
          const r = cityRaces[city];
          if (!r) return null;
          return (
            <text
              key={city + "-m"}
              x={p.cx}
              y={p.cy + 0.6}
              textAnchor="middle"
              className="map-label"
              pointerEvents="none"
            >
              {r.winner_party === "Democrat" ? "D" : r.winner_party === "Republican" ? "R" : "T"}+{r.margin.toFixed(0)}
            </text>
          );
        })}
      </g>
    </svg>
  );
}
