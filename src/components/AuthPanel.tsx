import { useState, type FormEvent } from "react";
import { supabase } from "@/integrations/supabase/client";
import { setStaySignedIn } from "@/lib/stay-signed-in";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";

export function AuthPanel({ stay, onStayChange }: { stay: boolean; onStayChange: (stay: boolean) => void }) {
  const [mode, setMode] = useState<"sign-in" | "create">("sign-in");
  const [email, setEmail] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [confirmationEmail, setConfirmationEmail] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setStaySignedIn(stay);
    try {
      if (mode === "create") {
        const { data, error: authError } = await supabase.auth.signUp({
          email: email.trim(),
          password,
          options: { emailRedirectTo: window.location.origin, data: { display_name: displayName.trim() } },
        });
        if (authError) throw authError;
        if (!data.session) setConfirmationEmail(email.trim());
      } else {
        const { error: authError } = await supabase.auth.signInWithPassword({ email: email.trim(), password });
        if (authError) throw authError;
      }
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Account access failed. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  if (confirmationEmail) {
    return <div className="w-full max-w-sm border bg-card p-6 text-left shadow-sm" role="status">
      <h2 className="font-display text-2xl font-bold">Check your email</h2>
      <p className="mt-3 text-sm leading-6 text-muted-foreground">We sent a confirmation link to <strong className="text-foreground">{confirmationEmail}</strong>. Open it to finish creating your account.</p>
      <Button variant="outline" className="mt-5 w-full" onClick={() => { setConfirmationEmail(""); setMode("sign-in"); setPassword(""); }}>Back to sign in</Button>
    </div>;
  }

  return <div className="w-full max-w-sm border bg-card p-6 text-left shadow-sm">
    <div className="grid grid-cols-2 gap-1 rounded-md bg-muted p-1" aria-label="Account access">
      <Button type="button" size="sm" variant={mode === "sign-in" ? "default" : "ghost"} onClick={() => { setMode("sign-in"); setError(""); }}>Sign in</Button>
      <Button type="button" size="sm" variant={mode === "create" ? "default" : "ghost"} onClick={() => { setMode("create"); setError(""); }}>Create account</Button>
    </div>
    <form className="mt-5 space-y-4" onSubmit={submit}>
      {mode === "create" && <div className="space-y-2">
        <label htmlFor="account-display-name" className="text-sm font-medium">Display name</label>
        <Input id="account-display-name" autoComplete="name" required maxLength={80} value={displayName} onChange={(event) => setDisplayName(event.target.value)} placeholder="Your name" />
      </div>}
      <div className="space-y-2">
        <label htmlFor="account-email" className="text-sm font-medium">Email</label>
        <Input id="account-email" type="email" autoComplete="email" required value={email} onChange={(event) => setEmail(event.target.value)} placeholder="you@example.com" />
      </div>
      <div className="space-y-2">
        <label htmlFor="account-password" className="text-sm font-medium">Password</label>
        <Input id="account-password" type="password" autoComplete={mode === "create" ? "new-password" : "current-password"} required minLength={6} value={password} onChange={(event) => setPassword(event.target.value)} placeholder="At least 6 characters" />
      </div>
      {error && <p role="alert" className="text-sm text-destructive">{error}</p>}
      <Button type="submit" className="w-full" disabled={busy}>{busy ? "Please wait…" : mode === "create" ? "Create account" : "Sign in"}</Button>
      <label className="flex cursor-pointer items-center justify-center gap-2 text-sm text-muted-foreground">
        <Checkbox checked={stay} onCheckedChange={(value) => onStayChange(value === true)} />
        Stay signed in on this device
      </label>
    </form>
  </div>;
}
