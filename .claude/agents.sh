#!/usr/bin/env bash
# Switch Claude subagents of this repo on/off: .claude/agents (on) <-> .claude/agents-off (off).
# usage: .claude/agents.sh list | on <name> | off <name>
set -euo pipefail
d="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$d/agents" "$d/agents-off"
case "${1:-list}" in
  list) echo "ON:";  ls "$d/agents"     | sed 's/\.md$//;s/^/  /'
        echo "OFF:"; ls "$d/agents-off" | sed 's/\.md$//;s/^/  /' ;;
  on)  mv "$d/agents-off/$2.md" "$d/agents/"  && echo "on: $2"  ;;
  off) mv "$d/agents/$2.md" "$d/agents-off/"  && echo "off: $2" ;;
  *) echo "usage: $0 list | on <name> | off <name>"; exit 1 ;;
esac
