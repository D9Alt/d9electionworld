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

- The election engine is the user's original Python file (public/sim/NorCal_Simulator_Full.py), run unchanged in the browser via Pyodide (src/lib/pyodide-sim.ts); never port its logic to TS, so results always match the user's code.
- Each user's NorCal.json is stored verbatim as text (simulations.history_text) so exports keep the simulator's exact format and key order.
