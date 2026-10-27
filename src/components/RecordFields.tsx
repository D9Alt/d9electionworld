/** All source fields remain accessible, including nested or future Python fields. */
export function RecordFields({ value }: { value: unknown }) {
  if (value == null) return <span className="text-muted-foreground">Not recorded</span>;
  if (typeof value !== "object") return <span className="break-words">{typeof value === "boolean" ? value ? "Yes" : "No" : String(value)}</span>;
  return <div className="space-y-1">{Object.entries(value).map(([key, item]) => <div key={key} className="border-b border-dashed py-2 last:border-0">
    {item != null && typeof item === "object" ? <details><summary className="cursor-pointer text-sm font-medium capitalize">{key.replaceAll("_", " ")}</summary><div className="pl-3 text-sm"><RecordFields value={item} /></div></details> : <div className="grid grid-cols-2 gap-3 text-sm"><span className="capitalize text-muted-foreground">{key.replaceAll("_", " ")}</span><RecordFields value={item} /></div>}
  </div>)}</div>;
}