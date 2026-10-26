// "Stay signed in" preference. When off, the session is cleared on the next browser session.
import { supabase } from "@/integrations/supabase/client";

const OPT_OUT = "norcal-ephemeral-session";
const ALIVE = "norcal-session-alive";

export function getStaySignedIn(): boolean {
  return localStorage.getItem(OPT_OUT) !== "1";
}

export function setStaySignedIn(stay: boolean) {
  if (stay) localStorage.removeItem(OPT_OUT);
  else localStorage.setItem(OPT_OUT, "1");
}

/** Call once on app boot. Signs out if the user opted out and this is a fresh browser session. */
export function applyStaySignedIn() {
  const freshBrowserSession = !sessionStorage.getItem(ALIVE);
  sessionStorage.setItem(ALIVE, "1");
  if (freshBrowserSession && !getStaySignedIn()) void supabase.auth.signOut();
}
