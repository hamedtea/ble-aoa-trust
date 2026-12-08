# Agent rules (V1.1.1 setup). Only Hamed edits this file.

| Agent | Default | Use |
|---|---|---|
| aoa-verifier | ON | after any change, before any commit or release |
| aoa-leakage-auditor | ON | folds, protocols, thresholds, anything fitted |
| aoa-reviewer | ON | every diff/patch before commit |
| aoa-text-sync | ON | results changed -> tutorial .tex and figures |
| aoa-release-gate | ON | only when Hamed asks to release/publish/push |
| aoa-memory-keeper | ON | after decisions, result changes, releases |
| aoa-figure-stylist | OFF | a figure must be added or restyled |
| aoa-experiment-worker | OFF | an agreed open item of docs/IMPROVEMENTS.md |
| aoa-deck-sync | OFF | Hamed asks to update the slide deck |

- Switch with `.claude/agents.sh on|off <name>` and add a line to .claude/memory/DECISIONS.md.
- Agents never start agents; the main session starts them and relays their results.
- Agents that only check (verifier, leakage-auditor, reviewer) never edit files.
- Switch an OFF agent off again when its task is delivered, dropped, or after two failed runs.
- Flow for a change: edit -> aoa-text-sync (if numbers moved) -> aoa-verifier -> aoa-leakage-auditor (if fitted/folds) ->
  aoa-reviewer -> commit -> aoa-memory-keeper. Release: + aoa-release-gate.
