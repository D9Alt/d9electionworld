<!-- LOVABLE:BEGIN -->
> [!IMPORTANT]
> This project is connected to [Lovable](https://lovable.dev). Avoid rewriting
> published git history — force pushing, or rebasing/amending/squashing commits
> that are already pushed — as it rewrites history on Lovable's side and the
> user will likely lose their project history.
>
> Commits you push to the connected branch sync back to Lovable and show up in
> the editor, so keep the branch in a working state.
<!-- LOVABLE:END -->

- The election engine is the user's original Python files (public/sim/NorCal_Simulator_Full.py + norcal_property_builder.py), run unchanged in the browser via Pyodide (src/lib/pyodide-sim.ts); never port its logic to TS, so results always match the user's code.
- Each user's NorCal.json (~100MB with property data) is stored byte-for-byte, gzipped, in the private `simulations` storage bucket at `<uid>/NorCal.json.gz`, so exports keep the simulator's exact format; the simulations table is legacy fallback only.
- Mount WorldProvider above all content routes; it owns account loading and raw save bytes so navigation preserves current state and all views use the same world.
- Derive politician appearances and tenures from the authoritative election_history and seat_history; preserve individual entries and registry-only people because flattened Python indexes are rebuildable summaries.
- Use compressed seed slices only when no personal world is loaded; never replace a loaded personal world's lookup or political records with static seed data.
- World definitions own simulator assets, optional property builders and partisan-index direction; normalize display values only, never rewrite raw JSON saves, so additional worlds retain their simulator formats.
- Texas's original Python schedule is preserved; its explicit modeled electorate is generated within Python and validated by Python tests, while unavailable housing records remain absent.
- Pennsylvania assets are reproducibly generated from WorldBox city zones and human actor records by scripts/build-pennsylvania.py; autonomous-region exclusions and location-specific names belong in its Python simulator and tests.
