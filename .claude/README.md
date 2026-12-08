# Claude setup of ble-aoa-trust (for colleagues)

This folder and `CLAUDE.md` give Claude Code the project memory and a set of project agents.

## Start
```bash
git clone https://github.com/hamedtea/ble-aoa-trust.git && cd ble-aoa-trust && git checkout v1
pip install -e .[dev]          # or: pip install -r requirements-lock.txt
claude                         # Claude Code (terminal, VS Code / JetBrains extension, or desktop app with this folder)
```
Nothing else to install: Claude Code reads `CLAUDE.md` (and the memory files it imports) automatically and finds the agents.

## What is where
| File | Use |
|---|---|
| `CLAUDE.md` | Loaded at every session start: project, commands, hard rules; imports the three memory files. |
| `.claude/memory/STATE.md` | Where things are, fold rules, reference numbers, open items. |
| `.claude/memory/DECISIONS.md` | Dated decision log (append only). |
| `.claude/memory/USER.md` | How Hamed (project owner) works and wants deliverables. |
| `.claude/agents/*.md` | Project agents that are ON: Claude can use them; `/agents` lists them. |
| `.claude/agents-off/*.md` | Agents that are OFF (not loaded). |
| `.claude/AGENT_RULES.md` | Which agent for what, the order of a change, who may edit what. |
| `.claude/agents.sh` | Switch agents: `.claude/agents.sh list`, `on <name>`, `off <name>` (restart Claude Code after). |

## Using the agents
Ask by name, e.g. "use aoa-verifier to check my change", "run aoa-leakage-auditor on the new folds",
"aoa-text-sync: update the tutorial to the new tables". Order for a change: edit -> aoa-text-sync (numbers moved) ->
aoa-verifier -> aoa-leakage-auditor (folds / anything fitted) -> aoa-reviewer -> commit -> aoa-memory-keeper.
aoa-release-gate only when Hamed asks for a release. To use an OFF agent: `.claude/agents.sh on aoa-deck-sync`.

## Good to know
- **Data is not in the repository.** Ask Hamed for `dfs_ipin2027.joblib` (DATA_ACCESS.md) and put it in `data/raw/`.
  Without it Claude can read and edit code and text; tests that need the data are skipped.
- **Never commit** `data/raw/`, `data/interim/`, `results/cache/`, the data password or `.claude/settings.local.json`
  (your personal Claude Code permissions; already in .gitignore).
- **Memory is shared through Git.** Updates of `.claude/memory/` reach others only when committed and pushed; send them to
  Hamed for approval. Only Hamed edits `.claude/AGENT_RULES.md`.
- `agents.sh` is bash: macOS/Linux; on Windows use Git Bash or WSL, or move the file between `agents/` and `agents-off/`.
- On claude.ai in the browser these files are not read automatically: attach `CLAUDE.md` (and STATE.md) to the chat.
