import data from "../../public/data/demographic-references.json";

export interface DemographicReference {
  scope: string; geography: string; culture: string; source_url?: string; period?: string;
  categories: { group: string; race: string; ethnicity: string; share: number }[];
}
export const demographicReferences = data as unknown as Record<string, Record<string, DemographicReference>>;
export interface DemographicPerson {
  name: string; home_city?: string | undefined; city?: string | undefined; culture?: string | undefined;
  demographic_group?: string | undefined; race?: string | undefined; ethnicity?: string | undefined;
}

export function identityDraw(world: string, city: string, name: string): number {
  let value = 2166136261;
  for (const byte of new TextEncoder().encode(`${world}|${city}|${name}`)) value = Math.imul(value ^ byte, 16777619) >>> 0;
  return value / 4294967296;
}

/** Deterministic simulated assignment, never semantic inference from a name. */
export function demographicProfile(world: string, person: DemographicPerson) {
  const city = person.home_city ?? person.city ?? "";
  const reference = demographicReferences[world]?.[city];
  if (!reference) return null;
  const draw = identityDraw(world, city, person.name);
  let cumulative = 0;
  let category = reference.categories.at(-1);
  for (const item of reference.categories) {
    cumulative += item.share;
    if (draw < cumulative) { category = item; break; }
  }
  if (!category) return null;
  return {
    group: person.demographic_group ?? category.group,
    race: person.race ?? category.race,
    ethnicity: person.ethnicity ?? category.ethnicity,
    culture: person.culture ?? reference.culture,
    reference,
  };
}