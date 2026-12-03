import { Link, useRouterState } from "@tanstack/react-router";
import { useWorld } from "@/lib/world";
import { useState } from "react";
import { Globe2, ChevronDown, LogOut, Vote, BookOpen, Users, Library, Search, Menu, ArrowUpRight, UserRound } from "lucide-react";
import { supabase } from "@/integrations/supabase/client";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog";
import { WorldSelection } from "./WorldSelection";
import { RegionMap } from "./RegionMap";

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
  const [menuOpen, setMenuOpen] = useState(false);
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  const navigation = <nav className="flex flex-col gap-2" aria-label="Main navigation">{LINKS.map((link) => <Button key={link.to} asChild variant="ghost" className={`nav-link h-11 w-full justify-start gap-3 px-3 text-sm ${pathname === link.to ? "nav-link-active" : ""}`}><Link to={link.to} onClick={() => setMenuOpen(false)} aria-current={pathname === link.to ? "page" : undefined}><link.icon className="size-4"/>{link.label}{pathname === link.to && <span className="ml-auto size-1.5 rounded-full bg-sidebar-primary"/>}</Link></Button>)}</nav>;
  const worldButton = <Button variant="ghost" aria-label="Choose world" disabled={loading} onClick={() => { setOpen(true); setMenuOpen(false); }} className="h-auto w-full justify-between gap-2 px-0 py-2 text-left text-sidebar-foreground"><span className="flex min-w-0 items-center gap-2"><Globe2 className="size-4 shrink-0"/><span className="truncate">{worldDef.shortName}</span></span><ChevronDown className="size-4 shrink-0"/></Button>;
  const account = <div className="mt-auto border-t border-sidebar-border pt-4"><div className="flex items-center gap-3"><span className="flex size-8 shrink-0 items-center justify-center rounded-full bg-sidebar-accent"><UserRound className="size-4"/></span><div className="min-w-0 flex-1"><p className="truncate text-xs font-medium">{guest ? "Guest workspace" : typeof user?.user_metadata?.['display_name'] === "string" ? user.user_metadata['display_name'] : "Your account"}</p><p className="mt-0.5 text-[10px] text-sidebar-foreground/60">{guest ? "Saved on this device" : "Private saved world"}</p></div>{user && <Button variant="ghost" size="icon" aria-label="Sign out" title="Sign out" className="size-8 text-sidebar-foreground" onClick={() => supabase.auth.signOut()}><LogOut/></Button>}{guest && <Button variant="ghost" size="icon" aria-label="Guest · Sign in" title="Sign in" className="size-8 text-sidebar-foreground" onClick={exitGuest}><ArrowUpRight/></Button>}</div></div>;
  return (
    <div className="modern-world-nav">
      <aside className="world-sidebar fixed inset-y-0 left-0 z-30 hidden w-60 flex-col bg-sidebar px-5 py-7 text-sidebar-foreground lg:flex"><Link to="/" className="flex items-center gap-3 text-xl font-semibold"><span className="flex size-9 items-center justify-center rounded-md bg-sidebar-primary text-sidebar-primary-foreground"><Vote className="size-5"/></span><span>Election<br/>World<span className="ml-1 text-sidebar-primary">.</span></span></Link><div className="mt-9"><p className="mb-3 text-[10px] font-medium uppercase text-sidebar-foreground/50">Workspace</p>{navigation}</div><div className="mt-8 border-t border-sidebar-border pt-4"><p className="text-[10px] uppercase text-sidebar-foreground/50">Current world · {world?.year ?? worldDef.firstYear}</p>{worldButton}<div className="mx-auto mt-3 w-32 opacity-80"><RegionMap world={worldDef} cityRaces={{}} selected={null} onSelect={() => setOpen(true)}/></div></div>{account}</aside>
      <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b bg-background/95 px-4 backdrop-blur lg:hidden"><Link to="/" className="flex items-center gap-2 font-semibold"><Vote className="size-5 text-primary"/>Election World</Link><div className="flex items-center gap-2"><span className="text-xs text-muted-foreground">{worldDef.shortName}</span><Button variant="ghost" size="icon" aria-label="Open navigation menu" title="Open menu" onClick={() => setMenuOpen(true)}><Menu/></Button></div></header>
      <Dialog open={menuOpen} onOpenChange={setMenuOpen}><DialogContent aria-describedby={undefined} className="mobile-side-menu border-sidebar-border bg-sidebar text-sidebar-foreground"><DialogTitle className="mb-6 text-xl">Election World</DialogTitle>{navigation}<div className="mt-6 border-t border-sidebar-border pt-4">{worldButton}</div>{account}</DialogContent></Dialog>
      <Dialog open={open} onOpenChange={setOpen}><DialogContent aria-describedby={undefined} className="world-dialog"><DialogTitle className="sr-only">Choose your world</DialogTitle><WorldSelection onChoose={() => setOpen(false)}/></DialogContent></Dialog>
    </div>
  );
}
