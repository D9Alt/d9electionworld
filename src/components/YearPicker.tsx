import { ChevronLeft, ChevronRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

export function YearPicker({ years, year, onChange }: { years: number[]; year: number | null; onChange: (year: number) => void }) {
  const index = year == null ? -1 : years.indexOf(year);
  return <div className="flex items-center gap-1">
    <Button size="icon" variant="outline" aria-label="Previous election" disabled={index <= 0} onClick={() => { const y = years[index - 1]; if (y != null) onChange(y); }}><ChevronLeft className="size-4" /></Button>
    <Select value={year?.toString() ?? ""} onValueChange={(v) => onChange(Number(v))}>
      <SelectTrigger className="w-28 font-mono" aria-label="Election year"><SelectValue placeholder="Year" /></SelectTrigger>
      <SelectContent>{[...years].reverse().map((y) => <SelectItem key={y} value={String(y)}>{y}</SelectItem>)}</SelectContent>
    </Select>
    <Button size="icon" variant="outline" aria-label="Next election" disabled={index < 0 || index >= years.length - 1} onClick={() => { const y = years[index + 1]; if (y != null) onChange(y); }}><ChevronRight className="size-4" /></Button>
  </div>;
}