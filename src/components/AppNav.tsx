import { Link, useRouterState } from "@tanstack/react-router";
import { supabase } from "@/integrations/supabase/client";
import { Button } from "@/components/ui/button";

const LINKS = [
  { to: "/", label: "Simulator" },
  { to: "/history", label: "History 2026–2224" },
  { to: "/lookup", label: "Lookup" },
  { to: "/politics", label: "Political History" },
] as const;

export function AppNav() {
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  return (
    <header className="sticky top-0 z-20 border-b bg-background/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        <Link to="/" className="font-display text-lg font-extrabold tracking-tight">
          NorCal <span className="text-muted-foreground">2226</span>
        </Link>
        <nav className="flex flex-1 flex-wrap items-center gap-1">
          {LINKS.map((l) => (
            <Link key={l.to} to={l.to}>
              <Button size="sm" variant={pathname === l.to ? "secondary" : "ghost"} className="font-mono text-xs">
                {l.label}
              </Button>
            </Link>
          ))}
        </nav>
        <Button size="sm" variant="ghost" className="font-mono text-xs" onClick={() => supabase.auth.signOut()}>
          Sign out
        </Button>
      </div>
    </header>
  );
}
