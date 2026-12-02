import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import type { User } from "@supabase/supabase-js";
import { supabase } from "@/integrations/supabase/client";
import { gzip, gunzip } from "./pyodide-sim";
import { loadSeedBytes, type ElectionsData, type Person, type PoliticalData, type PropertiesData } from "./data";
import { applyStaySignedIn } from "./stay-signed-in";
import { DEFAULT_WORLD, worldById, type WorldDef } from "./worlds";
import { toast } from "sonner";
import { readGuestSave, writeGuestSave } from "./guest-save";

export interface World extends ElectionsData, PoliticalData {
  politicians: Record<string, Person>;
  property_registry: PropertiesData;
}
interface WorldContextValue {
  user: User | null; authReady: boolean; loading: boolean; world: World | null; hasSave: boolean;
  guest: boolean; startGuest: () => void; exitGuest: () => void;
  worldDef: WorldDef; worldId: string; setWorldId: (id: string) => void;
  applyRaw: (bytes: Uint8Array | null) => void;
  ensureRaw: () => Promise<Uint8Array>;
  persist: (bytes: Uint8Array | null) => Promise<void>;
}
const WorldContext = createContext<WorldContextValue | null>(null);

const WORLD_KEY = "norcal-app:world";

export function WorldProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [guest, setGuest] = useState(false);
  useEffect(() => { setGuest(sessionStorage.getItem("election-world:guest") === "true"); }, []);
  function startGuest() { sessionStorage.setItem("election-world:guest", "true"); setGuest(true); }
  function exitGuest() { sessionStorage.removeItem("election-world:guest"); setGuest(false); }
  const [authReady, setAuthReady] = useState(false);
  const [loading, setLoading] = useState(false);
  const [world, setWorld] = useState<World | null>(null);
  const [hasSave, setHasSave] = useState(false);
  const [worldId, setWorldIdState] = useState<string>(DEFAULT_WORLD.id);
  useEffect(() => { try { const saved = localStorage.getItem(WORLD_KEY); if (saved) setWorldIdState(worldById(saved).id); } catch { /* private mode */ } }, []);
  const worldDef = worldById(worldId);
  const raw = useRef<Uint8Array | null>(null);
  const generation = useRef(0);
  const userId = user?.id;

  function setWorldId(id: string) {
    try { localStorage.setItem(WORLD_KEY, id); } catch { /* private mode */ }
    setWorldIdState(id);
  }
  function applyRaw(bytes: Uint8Array | null) {
    const parsed = bytes ? JSON.parse(new TextDecoder().decode(bytes)) as World : null;
    raw.current = bytes;
    setWorld(parsed);
  }
  useEffect(() => {
    applyStaySignedIn();
    const { data } = supabase.auth.onAuthStateChange((_event, session) => { setUser(session?.user ?? null); setAuthReady(true); });
    supabase.auth.getUser().then(({ data }) => { setUser(data.user); setAuthReady(true); });
    return () => data.subscription.unsubscribe();
  }, []);
  useEffect(() => {
    const id = ++generation.current;
    applyRaw(null); setHasSave(false);
    if (!userId && !guest) { setLoading(false); return; }
    setLoading(true);
    (async () => {
      try {
        if (!userId) {
          const saved = await readGuestSave(worldDef.id);
          const bytes = saved ? await gunzip(saved) : null;
          if (generation.current === id) { applyRaw(bytes); setHasSave(bytes !== null); }
          return;
        }
        const { data, error } = await supabase.storage.from("simulations").download(`${userId}/${worldDef.historyName}.gz`);
        if (data) {
          const bytes = await gunzip(data);
          if (generation.current === id) { applyRaw(bytes); setHasSave(true); }
          return;
        }
        if (error && !/not found|does not exist|404/i.test(error.message)) throw error;
        if (worldDef.id === "norcal") {
          const { data: legacy, error: legacyError } = await supabase.from("simulations").select("history_text").eq("user_id", userId).maybeSingle();
          if (legacyError) throw legacyError;
          if (legacy?.history_text && generation.current === id) { applyRaw(new TextEncoder().encode(legacy.history_text)); setHasSave(true); }
        }
      } catch { if (generation.current === id) toast.error("Couldn't load your saved world. Reload before simulating."); }
      finally { if (generation.current === id) setLoading(false); }
    })();
    return () => { generation.current++; };
  }, [userId, guest, worldDef.id]);
  async function ensureRaw() {
    if (raw.current) return raw.current;
    const bytes = await loadSeedBytes(worldDef);
    raw.current = bytes;
    return bytes;
  }
  async function persist(bytes: Uint8Array | null) {
    if (!userId) {
      if (!guest) throw new Error("Choose guest mode or sign in to save your world");
      await writeGuestSave(worldDef.id, bytes ? await gzip(bytes) : null);
      setHasSave(bytes !== null);
      return;
    }
    const bucket = supabase.storage.from("simulations");
    const path = `${userId}/${worldDef.historyName}.gz`;
    const { error } = bytes ? await bucket.upload(path, await gzip(bytes), { upsert: true, contentType: "application/gzip" }) : await bucket.remove([path]);
    if (error) throw error;
    if (worldDef.id === "norcal") {
      const { error: legacyError } = await supabase.from("simulations").delete().eq("user_id", userId);
      if (legacyError) throw legacyError;
    }
    setHasSave(bytes !== null);
  }
  return <WorldContext.Provider value={{ user, guest: guest && !user, startGuest, exitGuest, authReady, loading, world, hasSave, worldDef, worldId, setWorldId, applyRaw, ensureRaw, persist }}>{children}</WorldContext.Provider>;
}
export function useWorld() {
  const value = useContext(WorldContext);
  if (!value) throw new Error("WorldProvider is required");
  return value;
}
