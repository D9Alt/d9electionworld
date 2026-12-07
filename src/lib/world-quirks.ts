import quirks from "../../public/sim/world_quirks.json";

type Rules = {
  governor_schedule?: string;
  governor_term_limits?: Record<string, number | null>;
  congressional_term_limits?: Record<string, number>;
};

const plural = (count: number, word: string) => `${count} ${word}${count === 1 ? "" : "s"}`;

/** Plain-language list of a world's special rules, read from the same file the Python engine uses. */
export function worldRules(worldId: string): string[] {
  const rules = (quirks as Record<string, Rules>)[worldId];
  const lines: string[] = [];
  if (worldId === "south-carolina") lines.push("No term limits for President or Governors");
  if (!rules) return lines;
  if (rules.governor_schedule === "presidential") lines.push("Governors are elected in presidential years");
  if (rules.governor_schedule === "every_cycle") lines.push("Governors serve two-year terms, elected every cycle");
  for (const [state, limit] of Object.entries(rules.governor_term_limits ?? {})) {
    const place = state === "*" ? "Governors" : `${state} governors`;
    lines.push(limit === null ? `${place} have no term limit` : `${place} are limited to ${plural(limit, "term")}`);
  }
  for (const [office, limit] of Object.entries(rules.congressional_term_limits ?? {})) lines.push(`${office}s are limited to ${plural(limit, "term")}`);
  return lines;
}
