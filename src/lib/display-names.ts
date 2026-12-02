/** Presentation only: original names remain save keys, links and identities. */
export function displayPersonName(value: string | null | undefined): string {
  if (!value) return "—";
  const cleaned = value.trim().replace(/\s+/g, " ").replace(/\s*\d+$/, "");
  if (!cleaned || cleaned === "Politician") return value.trim();
  return cleaned.replace(/([a-zà-öø-ÿ])([A-ZÀ-ÖØ-Þ])/g, "$1 $2")
    .replace(/\b(Mc|Mac|Le|De) (?=[A-ZÀ-ÖØ-Þ])/g, "$1");
}

export function displayCityName(value: string | null | undefined): string {
  if (!value) return "—";
  return value.trim().replace(/\s+/g, " ").replace(/\s*\d+$/, "")
    .replace(/^(New|North|South|East|West|Fort|Lake|San|Santa|Saint)(?=[A-Z])/, "$1 ");
}

export function displaySeatLabel(value: string): string {
  return value.split(" | ").map(displayCityName).join(" · ");
}