import { Link, useRouterState } from "@tanstack/react-router";
import { useWorld } from "@/lib/world";
import { useState } from "react";
import { Globe2, ChevronDown, LogOut, Vote, BookOpen, Users, Library, Search } from "lucide-react";
import { supabase } from "@/integrations/supabase/client";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog";
import { WorldSelection } from "./WorldSelection";

const LINKS = [
  { to: "/", label: "Simulator", icon: Vote },
  { to: "/history", label: "Elections", icon: BookOpen },
  { to: "/lookup", label: "Lookup", icon: Search },
  { to: "/politics", label: "Politics", icon: Users },
  { to: "/database", label: "Database", icon: Library },
] as const;

export function AppNav() {
  const { user, guest, exitGuest, world, worldDef, loading } = useWorld();
  const [open, setOpen] = useState(false);
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  return (
    <header className="modern-world-nav sticky top-0 z-20 border-b bg-background/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between border-b border-border/60 px-4 py-3"><Link to="/" className="flex items-center gap-2 font-semibold"><Vote className="size-5 text-primary"/>Election World</Link><span className="font-mono text-[10px] uppercase tracking-widest text-muted-foreground">{guest ? "Local guest session" : "World archives & elections"}</span></div>
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-4 gap-y-2 px-4 pt-3 sm:pb-3">
        <Button variant="ghost" aria-label="Choose world" disabled={loading} onClick={() => setOpen(true)} className="min-w-0 max-w-[80%] gap-2 px-0 font-semibold"><Globe2/><span className="truncate">{worldDef.shortName}</span><span className="font-mono text-xs text-muted-foreground">{world?.year ?? worldDef.firstYear}</span><ChevronDown/></Button>
        <nav className="order-3 flex w-full justify-between overflow-x-auto sm:order-none sm:w-auto sm:flex-1 sm:justify-center" aria-label="Main navigation">
          {LINKS.map((l) => (
            <Button key={l.to} asChild size="sm" variant="ghost" className={`nav-link h-12 flex-col gap-1 rounded-none px-2 text-[10px] sm:h-9 sm:flex-row sm:px-3 sm:text-xs ${pathname === l.to ? "nav-link-active" : ""}`}><Link to={l.to}><l.icon/>{l.label}</Link></Button>
          ))}
        </nav>
        {user && <Button size="icon" variant="ghost" className="ml-auto" aria-label="Sign out" title="Sign out" onClick={() => supabase.auth.signOut()}><LogOut/></Button>}
        {guest && <Button size="sm" variant="ghost" className="ml-auto" onClick={exitGuest}>Guest · Sign in</Button>}
      </div>
      <Dialog open={open} onOpenChange={setOpen}><DialogContent aria-describedby={undefined} className="world-dialog"><DialogTitle className="sr-only">Choose your world</DialogTitle><WorldSelection onChoose={() => setOpen(false)}/></DialogContent></Dialog>
    </header>
  );
}
