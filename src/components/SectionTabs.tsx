import { Button } from "@/components/ui/button";

export function SectionTabs<T extends string>({ items, value, onChange }: { items: readonly { value: T; label: string }[]; value: T; onChange: (value: T) => void }) {
  return <nav className="section-tabs" aria-label="View selection">{items.map((item) => <Button key={item.value} variant="ghost" aria-pressed={value === item.value} className={`section-tab ${value === item.value ? "section-tab-active" : ""}`} onClick={() => onChange(item.value)}>{item.label}</Button>)}</nav>;
}